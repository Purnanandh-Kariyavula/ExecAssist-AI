"""
AI Executive Assistant — Transcript Routes

Virtual token comes from X-Virtual-Token header per request.
Used for JIT authorization and filtering history.
"""

from fastapi import APIRouter, HTTPException, Request
from agent.models import TranscriptRequest, MeetingResponse
from agent.agent_loop import run_agent
from database import save_meeting, get_meeting, get_meetings

router = APIRouter(prefix="/api/transcript", tags=["Transcript"])


@router.post("/analyze", response_model=MeetingResponse)
async def analyze_transcript(request: Request, body: TranscriptRequest):
    """
    Analyze a meeting transcript using the AI agent.
    Requires X-Virtual-Token header.
    """
    virtual_token = request.headers.get("x-virtual-token", "")

    if not virtual_token:
        raise HTTPException(status_code=401, detail="X-Virtual-Token header is required")

    # Run the AI agent with JIT authorization
    agent_response = await run_agent(body.transcript, virtual_token=virtual_token)

    # Save to database with agent's token
    meeting_id = await save_meeting(
        transcript=body.transcript,
        analysis=agent_response.analysis.model_dump(),
        sync_results=agent_response.sync_results.model_dump(),
        virtual_token=virtual_token,
    )

    return MeetingResponse(
        id=meeting_id,
        summary=agent_response.analysis.summary,
        purpose=agent_response.analysis.purpose,
        highlights=agent_response.analysis.highlights,
        action_items=agent_response.analysis.action_items,
        cancellations=agent_response.analysis.cancellations,
        sync_results=agent_response.sync_results,
        thoughts=agent_response.thoughts,
        is_agentic=agent_response.is_agentic,
        created_at="just now",
    )


@router.get("/history")
async def get_history(request: Request, limit: int = 20, offset: int = 0):
    """Get meeting history filtered by the agent's virtual token."""
    virtual_token = request.headers.get("x-virtual-token", "")
    meetings = await get_meetings(limit=limit, offset=offset, virtual_token=virtual_token)
    return {"meetings": meetings, "total": len(meetings)}


@router.get("/{meeting_id}")
async def get_meeting_detail(meeting_id: int):
    """Get a specific meeting analysis by ID."""
    meeting = await get_meeting(meeting_id)
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting
