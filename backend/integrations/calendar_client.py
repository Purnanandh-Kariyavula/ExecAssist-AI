"""
AI Executive Assistant — Google Calendar Integration Client

Egress Proxy mode: All API requests are routed via the IAM Gateway Egress Proxy.
The client never handles Google credentials — they are injected by the Gateway.

Route (via proxy): ANY http://localhost:4000/api/proxy/Google Calendar/calendar/v3/...

Note: We use raw HTTP (requests library) instead of the Google SDK so that all
traffic can be routed through the IAM Gateway Egress Proxy.
"""

import requests
from datetime import datetime, timedelta, timezone
from config import settings


class CalendarClient:
    """Wrapper around Google Calendar REST API v3 via IAM Gateway Egress Proxy.

    Architecture:
        Agent App → IAM Gateway Proxy → Google Calendar API

    The Gateway injects OAuth2 Bearer tokens automatically.
    This client only needs the X-Virtual-Token.
    """

    # URL-encode the service name to handle the space in "Google Calendar"
    PROXY_SERVICE = "Google%20Calendar"

    def __init__(self, **kwargs):
        # All Calendar API calls route through the Egress Proxy.
        # The proxy's base URL is https://www.googleapis.com (from the catalog).
        # We add /calendar/v3 here as the API prefix before each endpoint.
        self.proxy_base_url = f"{settings.GATEWAY_URL}/api/proxy/{self.PROXY_SERVICE}/calendar/v3"
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Virtual-Token": settings.VIRTUAL_TOKEN,
        }

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """Forward a request to the Google Calendar API via the IAM Gateway Egress Proxy."""
        url = f"{self.proxy_base_url}{endpoint}"
        resp = requests.request(method, url, headers=self.headers, **kwargs)
        resp.raise_for_status()
        if resp.status_code == 204:
            return {}
        return resp.json()

    def create_event(
        self,
        title: str,
        date: str,
        description: str = "",
        duration_hours: int = 1,
    ) -> dict:
        """Create a calendar event via the egress proxy. Date: YYYY-MM-DD format."""
        start_dt = datetime.fromisoformat(date)
        end_dt = start_dt + timedelta(hours=duration_hours)

        event_body = {
            "summary": title,
            "description": description,
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            },
            "reminders": {
                "useDefault": False,
                "overrides": [{"method": "popup", "minutes": 30}],
            },
        }

        result = self._request("POST", "/calendars/primary/events", json=event_body)
        return {
            "id": result.get("id", ""),
            "title": title,
            "date": date,
            "url": result.get("htmlLink", ""),
        }

    def update_event(self, event_id: str, fields: dict) -> dict:
        """Update an existing calendar event via the egress proxy."""
        # Fetch current event first
        current = self._request("GET", f"/calendars/primary/events/{event_id}")

        if "title" in fields:
            current["summary"] = fields["title"]
        if "description" in fields:
            current["description"] = fields["description"]
        if "date" in fields:
            start_dt = datetime.fromisoformat(fields["date"])
            end_dt = start_dt + timedelta(hours=1)
            current["start"]["dateTime"] = start_dt.isoformat()
            current["end"]["dateTime"] = end_dt.isoformat()

        result = self._request("PUT", f"/calendars/primary/events/{event_id}", json=current)
        return {"id": event_id, "updated": True, "url": result.get("htmlLink", "")}

    def delete_event(self, event_id: str) -> dict:
        """Delete a calendar event via the egress proxy."""
        self._request("DELETE", f"/calendars/primary/events/{event_id}")
        return {"id": event_id, "deleted": True}

    def list_upcoming_events(self, days: int = 7) -> list[dict]:
        """List upcoming calendar events via the egress proxy."""
        now = datetime.now(timezone.utc).isoformat()
        end = (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()

        result = self._request("GET", "/calendars/primary/events", params={
            "timeMin": now,
            "timeMax": end,
            "maxResults": 20,
            "singleEvents": "true",
            "orderBy": "startTime",
        })

        events = result.get("items", [])
        return [
            {
                "id": event["id"],
                "title": event.get("summary", "No Title"),
                "start": event["start"].get("dateTime", event["start"].get("date")),
                "end": event["end"].get("dateTime", event["end"].get("date")),
                "description": event.get("description", ""),
                "url": event.get("htmlLink", ""),
            }
            for event in events
        ]
