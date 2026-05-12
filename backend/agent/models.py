"""
AI Executive Assistant — Pydantic Models
"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Priority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class ActionItem(BaseModel):
    """A task extracted from the meeting transcript."""
    description: str = Field(..., description="Clear description of the task")
    assignee: str = Field(default="Unassigned", description="Person responsible")
    priority: Priority = Field(default=Priority.MEDIUM, description="Task priority level")
    due_date: Optional[str] = Field(default=None, description="Due date in YYYY-MM-DD format")
    category: str = Field(default="General", description="Task category or project area")


class Cancellation(BaseModel):
    """A task or project that should be cancelled/removed."""
    description: str = Field(..., description="Description of what should be cancelled")
    reason: str = Field(default="", description="Reason for cancellation from the meeting")
    search_query: str = Field(default="", description="Keywords to search for matching Jira tasks")


class MeetingAnalysis(BaseModel):
    """Complete analysis of a meeting transcript."""
    summary: str = Field(..., description="Concise 2-3 sentence summary of the meeting")
    purpose: str = Field(..., description="One-line description of the meeting's purpose")
    highlights: list[str] = Field(default_factory=list, description="Key discussion points and decisions")
    action_items: list[ActionItem] = Field(default_factory=list, description="New tasks to create")
    cancellations: list[Cancellation] = Field(default_factory=list, description="Tasks/projects to cancel")


class SyncAction(BaseModel):
    """A single sync action performed (Jira or Calendar)."""
    service: str = Field(..., description="'jira' or 'calendar'")
    action: str = Field(..., description="'created', 'updated', or 'deleted'")
    item: str = Field(..., description="Description of what was synced")
    status: str = Field(default="success", description="'success', 'failed', or 'skipped'")
    detail: str = Field(default="", description="Additional detail (e.g. Jira issue key)")


class SyncResult(BaseModel):
    """Overall result of syncing actions to Jira and Calendar."""
    actions: list[SyncAction] = Field(default_factory=list)
    jira_tasks_created: int = 0
    jira_tasks_deleted: int = 0
    calendar_events_created: int = 0
    calendar_events_updated: int = 0
    errors: list[str] = Field(default_factory=list)


class TranscriptRequest(BaseModel):
    """API request body for transcript analysis."""
    transcript: str = Field(..., min_length=10, description="Meeting transcript text")


class AgentThought(BaseModel):
    """A single reasoning step from the AI agent."""
    step: int = Field(..., description="Step number in the agent's reasoning chain")
    thought: str = Field(..., description="What the agent was thinking")
    action: str = Field(..., description="The action it decided to take (tool call or finish)")
    result: str = Field(default="", description="The result of the action")


class AgentResponse(BaseModel):
    """Complete response from the AI agent — analysis + sync + reasoning."""
    analysis: MeetingAnalysis = Field(..., description="Extracted meeting analysis")
    sync_results: SyncResult = Field(default_factory=SyncResult, description="Results of syncing to Jira + Calendar")
    thoughts: list[AgentThought] = Field(default_factory=list, description="Agent's reasoning chain")
    is_agentic: bool = Field(default=True, description="True if agent loop ran (vs demo mock)")


class MeetingResponse(BaseModel):
    """API response for a processed meeting."""
    id: int
    summary: str
    purpose: str
    highlights: list[str]
    action_items: list[ActionItem]
    cancellations: list[Cancellation]
    sync_results: SyncResult
    thoughts: list[AgentThought] = Field(default_factory=list, description="Agent reasoning chain")
    is_agentic: bool = Field(default=False, description="Whether the agent loop was used")
    created_at: str
