"""
AI Executive Assistant — Mock Integration Clients

Used when real API keys are not configured (demo mode).
Provides realistic-looking mock data so the UI can be fully tested.
"""

import random
from datetime import datetime, timedelta


class MockJiraClient:
    """Mock Jira client that returns realistic fake data."""

    _counter = 100

    def create_task(
        self,
        summary: str,
        description: str = "",
        assignee: str | None = None,
        priority: str = "Medium",
        due_date: str | None = None,
    ) -> dict:
        MockJiraClient._counter += 1
        key = f"PROJ-{MockJiraClient._counter}"
        return {
            "key": key,
            "summary": summary,
            "url": f"https://demo.atlassian.net/browse/{key}",
        }

    def update_task(self, issue_key: str, fields: dict) -> dict:
        return {"key": issue_key, "updated_fields": list(fields.keys())}

    def delete_task(self, issue_key: str) -> dict:
        return {"key": issue_key, "summary": f"Deleted task {issue_key}", "deleted": True}

    def search_tasks(self, query: str) -> list[dict]:
        """Return mock search results based on query."""
        base_num = random.randint(50, 99)
        return [
            {
                "key": f"PROJ-{base_num}",
                "summary": f"Task matching: {query}",
                "status": "In Progress",
                "priority": "Medium",
                "url": f"https://demo.atlassian.net/browse/PROJ-{base_num}",
            },
        ]

    def get_my_tasks(self, max_results: int = 20) -> list[dict]:
        """Return a realistic mock backlog."""
        tasks = [
            {
                "key": "PROJ-42",
                "summary": "Implement user authentication flow",
                "status": "In Progress",
                "priority": "High",
                "assignee": "Alex Kumar",
                "due_date": "2026-02-28",
                "url": "https://demo.atlassian.net/browse/PROJ-42",
            },
            {
                "key": "PROJ-43",
                "summary": "Design new dashboard wireframes",
                "status": "To Do",
                "priority": "High",
                "assignee": "Sarah Chen",
                "due_date": "2026-03-05",
                "url": "https://demo.atlassian.net/browse/PROJ-43",
            },
            {
                "key": "PROJ-44",
                "summary": "API v3 migration — payment endpoints",
                "status": "In Progress",
                "priority": "High",
                "assignee": "Alex Kumar",
                "due_date": "2026-03-01",
                "url": "https://demo.atlassian.net/browse/PROJ-44",
            },
            {
                "key": "PROJ-45",
                "summary": "Write unit tests for notification service",
                "status": "To Do",
                "priority": "Medium",
                "assignee": "Jordan Lee",
                "due_date": "2026-03-10",
                "url": "https://demo.atlassian.net/browse/PROJ-45",
            },
            {
                "key": "PROJ-46",
                "summary": "Legacy reporting module cleanup",
                "status": "To Do",
                "priority": "Low",
                "assignee": "Unassigned",
                "due_date": None,
                "url": "https://demo.atlassian.net/browse/PROJ-46",
            },
            {
                "key": "PROJ-47",
                "summary": "Desktop app prototype — initial research",
                "status": "To Do",
                "priority": "Low",
                "assignee": "Unassigned",
                "due_date": None,
                "url": "https://demo.atlassian.net/browse/PROJ-47",
            },
        ]
        return tasks[:max_results]


class MockCalendarClient:
    """Mock Google Calendar client that returns realistic fake data."""

    _event_counter = 0

    def create_event(
        self,
        title: str,
        date: str,
        description: str = "",
        duration_hours: int = 1,
    ) -> dict:
        MockCalendarClient._event_counter += 1
        event_id = f"mock_event_{MockCalendarClient._event_counter}"
        return {
            "id": event_id,
            "title": title,
            "date": date,
            "url": f"https://calendar.google.com/event?eid={event_id}",
        }

    def update_event(self, event_id: str, fields: dict) -> dict:
        return {"id": event_id, "updated": True, "url": f"https://calendar.google.com/event?eid={event_id}"}

    def delete_event(self, event_id: str) -> dict:
        return {"id": event_id, "deleted": True}

    def list_upcoming_events(self, days: int = 7) -> list[dict]:
        """Return realistic mock upcoming events."""
        now = datetime.utcnow()
        events = [
            {
                "id": "mock_evt_1",
                "title": "Sprint Planning — Q1 Week 8",
                "start": (now + timedelta(hours=2)).isoformat() + "Z",
                "end": (now + timedelta(hours=3)).isoformat() + "Z",
                "description": "Discuss sprint goals and assign stories",
                "url": "https://calendar.google.com/event?eid=mock_evt_1",
            },
            {
                "id": "mock_evt_2",
                "title": "1:1 with Manager",
                "start": (now + timedelta(days=1, hours=4)).isoformat() + "Z",
                "end": (now + timedelta(days=1, hours=4, minutes=30)).isoformat() + "Z",
                "description": "Weekly check-in",
                "url": "https://calendar.google.com/event?eid=mock_evt_2",
            },
            {
                "id": "mock_evt_3",
                "title": "API v3 Migration Deadline",
                "start": (now + timedelta(days=3)).isoformat() + "Z",
                "end": (now + timedelta(days=3, hours=1)).isoformat() + "Z",
                "description": "All authentication endpoints must be migrated",
                "url": "https://calendar.google.com/event?eid=mock_evt_3",
            },
            {
                "id": "mock_evt_4",
                "title": "Design Review — Customer Dashboard",
                "start": (now + timedelta(days=5, hours=6)).isoformat() + "Z",
                "end": (now + timedelta(days=5, hours=7)).isoformat() + "Z",
                "description": "Review wireframes with stakeholders",
                "url": "https://calendar.google.com/event?eid=mock_evt_4",
            },
        ]
        return events
