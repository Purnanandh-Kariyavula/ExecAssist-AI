"""
AI Executive Assistant — Configuration

No credentials are loaded at startup. Everything comes via JIT 
gateway authorize calls. Only GATEWAY_URL and VIRTUAL_TOKEN are
read from .env.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")


class Settings:
    """Minimal settings — gateway connection only."""

    # ── Gateway connection ────────────────────
    GATEWAY_URL: str = os.getenv("GATEWAY_URL", "")
    VIRTUAL_TOKEN: str = os.getenv("VIRTUAL_TOKEN", "")

    # ── App ────────────────────────────────────
    DB_PATH: str = os.getenv("DB_PATH", "meetings.db")

    # These are populated at runtime via JIT
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")

    # Jira/Calendar — only used as fallbacks, real values come from JIT
    JIRA_DOMAIN: str = ""
    JIRA_EMAIL: str = ""
    JIRA_API_TOKEN: str = ""
    JIRA_PROJECT_KEY: str = "PROJ"
    GOOGLE_CREDENTIALS_PATH: str = "./credentials.json"
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4")

    @property
    def jira_configured(self) -> bool:
        """True when the gateway is set up (real creds come from JIT)."""
        return bool(self.GATEWAY_URL and self.VIRTUAL_TOKEN)

    @property
    def calendar_configured(self) -> bool:
        """True when the gateway is set up (real creds come from JIT)."""
        return bool(self.GATEWAY_URL and self.VIRTUAL_TOKEN)

    @property
    def ai_configured(self) -> bool:
        """True when the gateway is set up (real creds come from JIT)."""
        return bool(self.GATEWAY_URL and self.VIRTUAL_TOKEN)

    def __init__(self):
        if self.GATEWAY_URL and self.VIRTUAL_TOKEN:
            print(f"🔗  Gateway configured: {self.GATEWAY_URL}")
            print(f"   └─ API calls routed via IAM Gateway Egress Proxy")
        else:
            print("⚠️  GATEWAY_URL or VIRTUAL_TOKEN not set — proxy calls will fail")


settings = Settings()
