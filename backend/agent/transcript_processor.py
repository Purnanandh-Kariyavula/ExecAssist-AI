"""
AI Executive Assistant — Transcript Processor (Mock Only)

This module now only provides the mock analysis for demo mode.
In live mode, the AI agent loop (agent_loop.py) handles both
transcript analysis AND action execution.
"""

from agent.models import MeetingAnalysis, ActionItem, Cancellation, Priority


def _mock_analysis(transcript: str) -> MeetingAnalysis:
    """Generate a realistic mock analysis for demo mode."""
    return MeetingAnalysis(
        summary=(
            "The team discussed the Q1 product roadmap and reviewed progress on current sprints. "
            "Key decisions were made regarding the mobile app redesign timeline and resource allocation. "
            "Several action items were assigned with deadlines for the upcoming two weeks."
        ),
        purpose="Q1 Product Roadmap Review and Sprint Planning",
        highlights=[
            "Mobile app redesign moved to Phase 2 — team agreed on a modular approach",
            "Backend API migration to v3 is 80% complete, on track for March deadline",
            "New hire Sarah joining the frontend team next Monday",
            "Customer feedback dashboard feature approved for development",
            "Legacy reporting module will be deprecated by end of Q1",
        ],
        action_items=[
            ActionItem(
                description="Create wireframes for the new customer feedback dashboard",
                assignee="Sarah Chen",
                priority=Priority.HIGH,
                due_date="2026-03-01",
                category="Product Design",
            ),
            ActionItem(
                description="Complete API v3 migration for user authentication endpoints",
                assignee="Alex Kumar",
                priority=Priority.HIGH,
                due_date="2026-02-28",
                category="Backend",
            ),
            ActionItem(
                description="Write documentation for the new onboarding flow",
                assignee="Jordan Lee",
                priority=Priority.MEDIUM,
                due_date="2026-03-07",
                category="Documentation",
            ),
            ActionItem(
                description="Set up monitoring alerts for the payment service",
                assignee="Unassigned",
                priority=Priority.MEDIUM,
                due_date="2026-03-10",
                category="DevOps",
            ),
        ],
        cancellations=[
            Cancellation(
                description="Legacy reporting module development",
                reason="Module will be deprecated by end of Q1; no further investment needed",
                search_query="legacy reporting module",
            ),
            Cancellation(
                description="Desktop app prototype",
                reason="Team decided to focus exclusively on mobile-first strategy",
                search_query="desktop app prototype",
            ),
        ],
    )
