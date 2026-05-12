"""
AI Executive Assistant — Agent Loop

The core agentic engine: uses Gemini's function calling to let the AI
decide which tools to invoke, in what order, based on the meeting transcript.

Networking model (all traffic via IAM Gateway Egress Proxy):
  - Gemini API: Gemini SDK http_options.base_url → Gateway → Gemini API
  - Jira API:   JiraClient  → Gateway → Atlassian API
  - Calendar:   CalendarClient → Gateway → Google Calendar API
  The Agent Application holds ZERO credentials.
"""

import json
from datetime import date
from google import genai
from google.genai import types

from config import settings
from agent.tools import ALL_TOOLS, set_virtual_token
from agent.models import (
    MeetingAnalysis, ActionItem, Cancellation, Priority,
    SyncAction, SyncResult, AgentThought, AgentResponse,
)


AGENT_SYSTEM_PROMPT = """You are an expert AI executive assistant agent. You analyze meeting transcripts and take autonomous actions to organize the team's work.

You have access to tools for Jira (task management) and Google Calendar (scheduling). You MUST use these tools to take action — do not just describe what should be done.

Your process:
1. ANALYZE the transcript: identify the summary, purpose, highlights, action items, and cancellations.
2. ACT on what you find:
   - For each action item: create a Jira task using the create_jira_task tool.
   - For each action item with a due date: create a calendar event using create_calendar_event.
   - For anything cancelled: search for matching Jira tasks using search_jira_tasks, then delete them using delete_jira_task.
3. THINK before acting: you may optionally check the existing backlog (get_jira_backlog) or calendar (list_calendar_events) to avoid duplicates or conflicts.
4. ADAPT: if a tool call fails, decide whether to retry, skip, or try an alternative approach.

After completing all actions, respond with your final analysis in EXACTLY this JSON format (no markdown, no extra text):
{{
  "summary": "Concise 2-3 sentence summary of the meeting",
  "purpose": "One-line purpose of the meeting",
  "highlights": ["highlight1", "highlight2"],
  "action_items": [
    {{
      "description": "Clear task description",
      "assignee": "Person responsible",
      "priority": "High|Medium|Low",
      "due_date": "YYYY-MM-DD or null",
      "category": "Task category"
    }}
  ],
  "cancellations": [
    {{
      "description": "What was cancelled",
      "reason": "Why it was cancelled",
      "search_query": "Keywords used to find matching tasks"
    }}
  ]
}}

Today's date is {today}. Be specific about assignees and dates. If no assignee is clear, use "Unassigned". If no due date is mentioned, use null.

IMPORTANT: You MUST call the tools FIRST to take actions, and ONLY THEN provide the final JSON summary as your last message."""


async def run_agent(transcript: str, virtual_token: str = "") -> AgentResponse:
    """
    Run the AI agent on a transcript.

    Zero-credential model:
      - Sets the per-request virtual token for Jira/Calendar proxy calls.
      - Points the Gemini SDK at the IAM Gateway proxy via http_options.
      - The Gateway injects the real GEMINI_API_KEY for every SDK call.
    """
    vt = virtual_token or settings.VIRTUAL_TOKEN
    if not vt:
        raise ValueError("No virtual token provided")

    # Set token so Jira / Calendar proxy calls attach it to requests
    set_virtual_token(vt)

    return await _run_gemini_agent(transcript, vt)


async def _run_gemini_agent(transcript: str, virtual_token: str) -> AgentResponse:
    """Run the agent using Gemini with manual function calling loop.

    Routes all Gemini SDK calls through the IAM Gateway Egress Proxy using
    http_options.base_url. The Gateway injects the real x-goog-api-key header.
    The api_key value here is a placeholder — the Gateway overwrites it.
    """
    client = genai.Client(
        api_key="via-iam-gateway",  # placeholder — Gateway injects the real key
        http_options=types.HttpOptions(
            base_url=f"{settings.GATEWAY_URL}/api/proxy/Gemini",
            headers={"X-Virtual-Token": virtual_token},
        ),
    )
    today = date.today().isoformat()

    thoughts: list[AgentThought] = []
    sync_actions: list[SyncAction] = []
    jira_created = 0
    jira_deleted = 0
    calendar_created = 0
    errors: list[str] = []

    # Map function names to actual callables
    tool_functions = {f.__name__: f for f in ALL_TOOLS}

    # Build tool declarations using from_callable with the real client
    func_declarations = []
    for f in ALL_TOOLS:
        fd = types.FunctionDeclaration.from_callable(callable=f, client=client)
        func_declarations.append(fd)

    config = types.GenerateContentConfig(
        system_instruction=AGENT_SYSTEM_PROMPT.format(today=today),
        tools=[types.Tool(function_declarations=func_declarations)],
        temperature=0.3,
    )

    # Start the conversation
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(
                text=f"Analyze this meeting transcript and take all necessary actions:\n\n{transcript}"
            )],
        )
    ]

    max_iterations = 15
    final_text = ""

    for iteration in range(max_iterations):
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=contents,
            config=config,
        )

        candidate = response.candidates[0]

        # Check if there are function calls
        function_calls = [
            part.function_call
            for part in candidate.content.parts
            if part.function_call is not None
        ]

        if not function_calls:
            # No more tool calls — agent is done, extract final text
            final_text = "".join(
                part.text for part in candidate.content.parts
                if part.text is not None
            ).strip()

            thoughts.append(AgentThought(
                step=len(thoughts) + 1,
                thought="Completed all actions. Providing final analysis.",
                action="finish",
                result="Final analysis generated.",
            ))
            break

        # Add the model's response to conversation history
        contents.append(candidate.content)

        # Process each function call
        function_response_parts = []
        for fc in function_calls:
            func_name = fc.name
            func_args = dict(fc.args) if fc.args else {}

            # Record the agent's thought
            thought_desc = f"Calling {func_name}({', '.join(f'{k}={repr(v)[:50]}' for k, v in func_args.items())})"
            thoughts.append(AgentThought(
                step=len(thoughts) + 1,
                thought=f"Decided to call tool: {func_name}",
                action=thought_desc,
                result="",  # Will be filled below
            ))

            # Execute the function
            if func_name in tool_functions:
                try:
                    result = tool_functions[func_name](**func_args)
                    thoughts[-1].result = json.dumps(result, default=str)[:200]

                    # Track sync actions
                    _track_sync_action(
                        func_name, func_args, result,
                        sync_actions, errors,
                    )
                    # Update counters
                    if func_name == "create_jira_task" and result.get("status") == "success":
                        jira_created += 1
                    elif func_name == "delete_jira_task" and result.get("status") == "success":
                        jira_deleted += 1
                    elif func_name == "create_calendar_event" and result.get("status") == "success":
                        calendar_created += 1

                except Exception as e:
                    result = {"status": "error", "message": str(e)}
                    thoughts[-1].result = f"Error: {e}"
                    errors.append(f"{func_name} failed: {e}")
            else:
                result = {"status": "error", "message": f"Unknown tool: {func_name}"}
                thoughts[-1].result = f"Unknown tool: {func_name}"

            function_response_parts.append(
                types.Part.from_function_response(
                    name=func_name,
                    response=result,
                )
            )

        # Add function responses back to conversation
        contents.append(
            types.Content(
                role="user",
                parts=function_response_parts,
            )
        )

    # Parse the final analysis from the agent's last text response
    analysis = _parse_final_text(final_text)

    sync_result = SyncResult(
        actions=sync_actions,
        jira_tasks_created=jira_created,
        jira_tasks_deleted=jira_deleted,
        calendar_events_created=calendar_created,
        errors=errors,
    )

    return AgentResponse(
        analysis=analysis,
        sync_results=sync_result,
        thoughts=thoughts,
        is_agentic=True,
    )


def _track_sync_action(
    func_name: str,
    func_args: dict,
    result: dict,
    sync_actions: list[SyncAction],
    errors: list[str],
):
    """Track a tool call as a SyncAction for the UI."""
    status = result.get("status", "unknown")

    if func_name == "create_jira_task":
        task_info = result.get("task", {})
        sync_actions.append(SyncAction(
            service="jira",
            action="created",
            item=func_args.get("summary", "Unknown task"),
            status=status,
            detail=f"Created {task_info.get('key', 'N/A')}" if status == "success"
                   else result.get("message", ""),
        ))
    elif func_name == "delete_jira_task":
        sync_actions.append(SyncAction(
            service="jira",
            action="deleted",
            item=func_args.get("issue_key", "Unknown"),
            status=status,
            detail=f"Deleted {func_args.get('issue_key', '')}" if status == "success"
                   else result.get("message", ""),
        ))
    elif func_name == "search_jira_tasks":
        count = result.get("count", 0)
        sync_actions.append(SyncAction(
            service="jira",
            action="searched",
            item=f"Search: {func_args.get('query', '')}",
            status=status,
            detail=f"Found {count} matching task(s)",
        ))
    elif func_name == "get_jira_backlog":
        count = result.get("count", 0)
        sync_actions.append(SyncAction(
            service="jira",
            action="searched",
            item="Checked project backlog",
            status=status,
            detail=f"{count} active task(s)",
        ))
    elif func_name == "create_calendar_event":
        event_info = result.get("event", {})
        sync_actions.append(SyncAction(
            service="calendar",
            action="created",
            item=func_args.get("title", "Unknown event"),
            status=status,
            detail=f"Event {event_info.get('id', 'N/A')}" if status == "success"
                   else result.get("message", ""),
        ))
    elif func_name == "list_calendar_events":
        count = result.get("count", 0)
        sync_actions.append(SyncAction(
            service="calendar",
            action="searched",
            item="Checked upcoming events",
            status=status,
            detail=f"{count} upcoming event(s)",
        ))

    if status == "error":
        errors.append(f"{func_name}: {result.get('message', 'Unknown error')}")


def _parse_final_text(text: str) -> MeetingAnalysis:
    """Parse the agent's final JSON text into a MeetingAnalysis."""
    # Clean up markdown code blocks
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text[:-3].strip()

    try:
        result = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        # If parsing fails, return a basic analysis with the raw text
        return MeetingAnalysis(
            summary=text[:500] if text else "Analysis could not be parsed.",
            purpose="Meeting analysis",
            highlights=[],
            action_items=[],
            cancellations=[],
        )

    return MeetingAnalysis(
        summary=result.get("summary", ""),
        purpose=result.get("purpose", ""),
        highlights=result.get("highlights", []),
        action_items=[
            ActionItem(
                description=item.get("description", ""),
                assignee=item.get("assignee", "Unassigned"),
                priority=Priority(item.get("priority", "Medium")),
                due_date=item.get("due_date"),
                category=item.get("category", "General"),
            )
            for item in result.get("action_items", [])
        ],
        cancellations=[
            Cancellation(
                description=item.get("description", ""),
                reason=item.get("reason", ""),
                search_query=item.get("search_query", ""),
            )
            for item in result.get("cancellations", [])
        ],
    )
