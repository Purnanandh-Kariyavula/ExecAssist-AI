"""
AI Executive Assistant — Agent Tools

Security model: ALL outbound traffic routes via the IAM Gateway Egress Proxy.

  - Gemini:          SDK http_options.base_url → Gateway → Gemini API
  - Jira:            JiraClient → Gateway → Atlassian API
  - Google Calendar: CalendarClient → Gateway → Google Calendar API

  The Agent Application holds ZERO credentials.
  The virtual_token is set per-request by agent_loop.py.
"""

from config import settings


GATEWAY_URL = settings.GATEWAY_URL

# Mutable virtual token — set per request by agent_loop
_virtual_token = ""


def set_virtual_token(token: str):
    """Called by agent_loop before each run to set the active token."""
    global _virtual_token
    _virtual_token = token


# ── Client factories (Egress Proxy) ──────────────────────────────────────────

def _get_jira_client():
    """Instantiate JiraClient for Egress Proxy mode.

    All API calls route via the IAM Gateway. No credentials needed —
    the Gateway decrypts and injects auth headers in transit.
    """
    from integrations.jira_client import JiraClient
    return JiraClient()


def _get_calendar_client():
    """Instantiate CalendarClient for Egress Proxy mode.

    All API calls route via the IAM Gateway. No credentials needed —
    the Gateway injects OAuth2 Bearer tokens in transit.
    """
    from integrations.calendar_client import CalendarClient
    return CalendarClient()


# ── Jira Tools ────────────────────────────────────────────────────────────────


def create_jira_task(summary: str, description: str, assignee: str, priority: str, due_date: str) -> dict:
    """Create a new Jira task for an action item from the meeting.

    Args:
        summary: Clear, concise title for the Jira task.
        description: Detailed description including context from the meeting.
        assignee: Person responsible. Use 'Unassigned' if unclear.
        priority: Priority level — 'High', 'Medium', or 'Low'.
        due_date: Due date in YYYY-MM-DD format. Use empty string if no deadline.
    Returns:
        Dictionary with the created task's key, summary, and URL.
    """
    try:
        client = _get_jira_client()
        result = client.create_task(
            summary=summary,
            description=description,
            assignee=assignee if assignee != "Unassigned" else None,
            priority=priority,
            due_date=due_date if due_date else None,
        )
        return {"status": "success", "task": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def search_jira_tasks(query: str) -> dict:
    """Search for existing Jira tasks matching a keyword query.
    Args:
        query: Keywords to search for in task summaries and descriptions.
    Returns:
        Dictionary with a list of matching tasks.
    """
    try:
        client = _get_jira_client()
        tasks = client.search_tasks(query)
        return {"status": "success", "tasks": tasks, "count": len(tasks)}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def delete_jira_task(issue_key: str) -> dict:
    """Delete a Jira task by its issue key (e.g., 'PROJ-42').
    Args:
        issue_key: The Jira issue key to delete.
    Returns:
        Dictionary confirming deletion or error.
    """
    try:
        client = _get_jira_client()
        result = client.delete_task(issue_key)
        return {"status": "success", "deleted": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def get_jira_backlog() -> dict:
    """Get the current Jira project backlog (open tasks).
    Returns:
        Dictionary with the list of current backlog tasks.
    """
    try:
        client = _get_jira_client()
        tasks = client.get_my_tasks()
        return {"status": "success", "tasks": tasks, "count": len(tasks)}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ── Calendar Tools ─────────────────────────────────────────────────────────────


def create_calendar_event(title: str, date: str, description: str) -> dict:
    """Create a Google Calendar event.
    Args:
        title: Event title.
        date: Event date in YYYY-MM-DD format.
        description: Event description.
    Returns:
        Dictionary with the created event's details.
    """
    try:
        client = _get_calendar_client()
        result = client.create_event(title=title, date=date, description=description)
        return {"status": "success", "event": result}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def list_calendar_events(days: int) -> dict:
    """List upcoming Google Calendar events.
    Args:
        days: Number of days ahead to look.
    Returns:
        Dictionary with the list of upcoming events.
    """
    try:
        client = _get_calendar_client()
        events = client.list_upcoming_events(days=days)
        return {"status": "success", "events": events, "count": len(events)}
    except Exception as e:
        return {"status": "error", "message": str(e)}


# ── Tool Registry ──────────────────────────────────────────────────────────────

ALL_TOOLS = [
    create_jira_task,
    search_jira_tasks,
    delete_jira_task,
    get_jira_backlog,
    create_calendar_event,
    list_calendar_events,
]
