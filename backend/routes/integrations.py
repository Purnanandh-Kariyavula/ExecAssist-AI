"""
AI Executive Assistant — Integration Status Routes
"""

from fastapi import APIRouter, HTTPException
from config import settings

router = APIRouter(prefix="/api", tags=["Integrations"])


@router.get("/integrations/status")
async def integration_status():
    """Check the connection status of Jira and Calendar integrations."""
    return {
        "jira": {
            "configured": settings.jira_configured,
            "domain": settings.JIRA_DOMAIN or None,
            "project_key": settings.JIRA_PROJECT_KEY if settings.jira_configured else None,
            "status": "connected" if settings.jira_configured else "not connected",
        },
        "calendar": {
            "configured": settings.calendar_configured,
            "status": "connected" if settings.calendar_configured else "not connected",
        },
        "ai": {
            "configured": settings.ai_configured,
            "provider": settings.AI_PROVIDER,
            "model": settings.GEMINI_MODEL if settings.AI_PROVIDER == "gemini" else settings.OPENAI_MODEL,
            "status": "connected" if settings.ai_configured else "not connected",
        },
    }


@router.get("/jira/tasks")
async def get_jira_tasks():
    """Get current Jira backlog tasks."""
    if not settings.jira_configured:
        raise HTTPException(
            status_code=503,
            detail="Jira is not connected. Add JIRA_DOMAIN, JIRA_EMAIL, and JIRA_API_TOKEN to the IAM Gateway vault."
        )

    from integrations.jira_client import JiraClient
    client = JiraClient()
    try:
        tasks = client.get_my_tasks()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Jira connection failed: {e}")

    return {"tasks": tasks, "total": len(tasks)}


@router.get("/calendar/events")
async def get_calendar_events(days: int = 7):
    """Get upcoming calendar events."""
    if not settings.calendar_configured:
        raise HTTPException(
            status_code=503,
            detail="Google Calendar is not connected. Add GOOGLE_CREDENTIALS to the IAM Gateway vault."
        )

    from integrations.calendar_client import CalendarClient
    try:
        client = CalendarClient()
        events = client.list_upcoming_events(days=days)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Calendar connection failed: {e}")

    return {"events": events, "total": len(events)}
