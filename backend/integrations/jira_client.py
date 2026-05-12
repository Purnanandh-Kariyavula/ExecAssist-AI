"""
AI Executive Assistant — Jira Integration Client

Egress Proxy mode: All API requests are forwarded to the IAM Gateway
Egress Proxy endpoint. The agent never handles Jira credentials — they
are injected by the Gateway in transit.

The Gateway also enriches the request body before forwarding:
  - Replaces placeholder project keys with the real JIRA_PROJECT_KEY from vault
  - Sets the correct JIRA_DOMAIN for URL building
  - Injects Authorization: Basic headers automatically
"""

import requests
from config import settings


class JiraClient:
    """Wrapper around the IAM Gateway Egress Proxy for Jira REST API v3.

    Architecture:
        Agent App → IAM Gateway Proxy → Atlassian API

    The Gateway injects Authorization: Basic headers automatically.
    This client only needs the X-Virtual-Token.
    """

    def __init__(self, project_key: str = None, domain: str = None, **kwargs):
        # All API calls route through the Egress Proxy — no direct Atlassian access
        self.proxy_base_url = f"{settings.GATEWAY_URL}/api/proxy/Jira/rest/api/3"
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "X-Virtual-Token": settings.VIRTUAL_TOKEN,
        }
        # Placeholder values — Gateway enriches request body with real values from vault
        self.domain = domain or ""
        self.project_key = project_key or "__JIRA_PROJECT_KEY__"

    def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        """Forward a request to the Jira API via the IAM Gateway Egress Proxy.

        The proxy handles:
        - Authentication header injection  (Authorization: Basic ...)
        - Credential decryption from vault
        - Access level enforcement
        - Request logging
        """
        url = f"{self.proxy_base_url}{endpoint}"
        resp = requests.request(method, url, headers=self.headers, **kwargs)
        resp.raise_for_status()
        if resp.status_code == 204:
            return {}
        return resp.json()

    def create_task(
        self,
        summary: str,
        description: str = "",
        assignee: str | None = None,
        priority: str = "Medium",
        due_date: str | None = None,
    ) -> dict:
        """Create a new Jira issue via the egress proxy."""
        fields = {
            "project": {"key": self.project_key},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": description or summary}],
                    }
                ],
            },
            "issuetype": {"name": "Task"},
            "priority": {"name": priority},
        }
        if due_date:
            fields["duedate"] = due_date

        result = self._request("POST", "/issue", json={"fields": fields})
        key = result.get("key", "UNKNOWN")
        return {
            "key": key,
            "summary": summary,
            "url": f"https://{self.domain}/browse/{key}",
        }

    def update_task(self, issue_key: str, fields: dict) -> dict:
        """Update an existing Jira issue via the egress proxy."""
        update_fields = {}
        if "summary" in fields:
            update_fields["summary"] = fields["summary"]
        if "duedate" in fields:
            update_fields["duedate"] = fields["duedate"]

        self._request("PUT", f"/issue/{issue_key}", json={"fields": update_fields})
        return {"key": issue_key, "updated_fields": list(fields.keys())}

    def delete_task(self, issue_key: str) -> dict:
        """Delete a Jira issue via the egress proxy."""
        try:
            issue = self._request("GET", f"/issue/{issue_key}?fields=summary")
            summary = issue.get("fields", {}).get("summary", issue_key)
        except Exception:
            summary = issue_key

        self._request("DELETE", f"/issue/{issue_key}")
        return {"key": issue_key, "summary": summary, "deleted": True}

    def search_tasks(self, query: str) -> list[dict]:
        """Search for tasks using JQL text search via the egress proxy."""
        jql = f'project = {self.project_key} AND text ~ "{query}" ORDER BY created DESC'
        payload = {
            "jql": jql,
            "maxResults": 10,
            "fields": ["summary", "status", "priority", "assignee"],
        }
        result = self._request("POST", "/search/jql", json=payload)
        issues = result.get("issues", [])
        return [
            {
                "key": issue["key"],
                "summary": issue["fields"]["summary"],
                "status": issue["fields"]["status"]["name"],
                "priority": (
                    issue["fields"].get("priority", {}).get("name", "Medium")
                    if issue["fields"].get("priority") else "Medium"
                ),
                "url": f"https://{self.domain}/browse/{issue['key']}",
            }
            for issue in issues
        ]

    def get_my_tasks(self, max_results: int = 20) -> list[dict]:
        """Fetch current backlog tasks via the egress proxy."""
        jql = f"project = {self.project_key} AND status != Done ORDER BY priority DESC, created DESC"
        payload = {
            "jql": jql,
            "maxResults": max_results,
            "fields": ["summary", "status", "priority", "assignee", "duedate"],
        }
        result = self._request("POST", "/search/jql", json=payload)
        issues = result.get("issues", [])
        return [
            {
                "key": issue["key"],
                "summary": issue["fields"]["summary"],
                "status": issue["fields"]["status"]["name"],
                "priority": (
                    issue["fields"].get("priority", {}).get("name", "Medium")
                    if issue["fields"].get("priority") else "Medium"
                ),
                "assignee": (
                    issue["fields"]["assignee"]["displayName"]
                    if issue["fields"].get("assignee")
                    else "Unassigned"
                ),
                "due_date": issue["fields"].get("duedate"),
                "url": f"https://{self.domain}/browse/{issue['key']}",
            }
            for issue in issues
        ]
