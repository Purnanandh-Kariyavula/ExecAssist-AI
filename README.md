# 🤖 AI Executive Assistant — Agent Application

An **AI-powered executive assistant** that autonomously analyzes meeting transcripts and takes action — creating Jira tasks, scheduling Google Calendar events, and cleaning up cancelled items — all routed securely through an **IAM Gateway Egress Proxy**.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **Agentic AI** | Uses Gemini's function-calling to autonomously decide which tools to invoke |
| 📝 **Transcript Analysis** | Extracts summaries, action items, highlights, and cancellations |
| 🔧 **Jira Integration** | Creates, searches, and deletes Jira tasks automatically |
| 📅 **Calendar Integration** | Schedules Google Calendar events for action items with due dates |
| 🔒 **Zero-Credential Architecture** | The app holds **no API keys** — all credentials are injected at runtime via the IAM Gateway |
| 📊 **Meeting History** | Stores and displays past meeting analyses with an SQLite database |

---

## 🏗️ Architecture

```
┌─────────────────┐       ┌─────────────────┐       ┌────────────────────┐
│   React Frontend │──────▶│  FastAPI Backend │──────▶│   IAM Gateway      │
│   (Vite + React) │       │  (Python)        │       │   (Egress Proxy)   │
└─────────────────┘       └─────────────────┘       └────────┬───────────┘
                                                             │
                                              ┌──────────────┼──────────────┐
                                              ▼              ▼              ▼
                                         Gemini API    Jira Cloud    Google Calendar
```

- **Frontend** — React 18 with Vite, React Router, and Framer Motion
- **Backend** — FastAPI with an agentic AI loop powered by Google Gemini
- **IAM Gateway** — Egress Proxy that injects real API credentials per request using a virtual token

---

## 📋 Prerequisites

- **Python** 3.10+
- **Node.js** 18+ and **npm**
- **IAM Gateway** running locally on port `4000` (required for all API calls)
- A valid **Virtual Token** from the IAM Gateway

---

## 🚀 Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/Agent-Application.git
cd Agent-Application
```

### 2. Set Up Environment Variables

Create a `.env` file in the **project root**:

```env
# ── IAM Gateway ──────────────────────────
GATEWAY_URL=http://localhost:4000
VIRTUAL_TOKEN=<your-virtual-token>

# ── Database ─────────────────────────────
DB_PATH=meetings.db
```

> **Note:** No API keys for Gemini, Jira, or Google Calendar are needed here. The IAM Gateway injects them at runtime.

### 3. Set Up the Backend

```bash
# Navigate to the backend directory
cd backend

# Create and activate a Python virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# Install dependencies
pip install -r requirements.txt
```

### 4. Set Up the Frontend

```bash
# Navigate to the frontend directory (from the project root)
cd frontend

# Install dependencies
npm install
```

### 5. Run the Application

You need **three terminals** running simultaneously:

#### Terminal 1 — IAM Gateway

```bash
# Start the IAM Gateway (refer to IAM Gateway documentation)
# It should be running on http://localhost:4000
```

#### Terminal 2 — Backend (FastAPI)

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

#### Terminal 3 — Frontend (Vite Dev Server)

```bash
cd frontend
npm run dev
```

The app will be available at **http://localhost:5173**.

---

## 📁 Project Structure

```
Agent-Application/
├── .env                        # Environment variables (not committed)
├── .gitignore
├── README.md
├── backend/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Settings & environment config
│   ├── database.py             # SQLite database (aiosqlite)
│   ├── requirements.txt        # Python dependencies
│   ├── agent/
│   │   ├── agent_loop.py       # Core agentic AI loop (Gemini function calling)
│   │   ├── models.py           # Pydantic data models
│   │   ├── tools.py            # Tool definitions (Jira, Calendar)
│   │   └── transcript_processor.py
│   ├── integrations/
│   │   ├── jira_client.py      # Jira API client (via Gateway)
│   │   ├── calendar_client.py  # Google Calendar client (via Gateway)
│   │   └── mock_clients.py     # Mock clients for testing
│   └── routes/
│       ├── transcript.py       # /api/transcript endpoints
│       └── integrations.py     # /api/integrations endpoints
└── frontend/
    ├── package.json
    ├── vite.config.js          # Vite config with API proxy rules
    ├── index.html
    └── src/
        ├── App.jsx             # Root component with routing
        ├── main.jsx            # React entry point
        ├── index.css           # Global styles
        ├── api/                # API client utilities
        ├── components/         # Reusable UI components
        │   ├── Navbar.jsx
        │   ├── ActionItemCard.jsx
        │   ├── SyncTimeline.jsx
        │   ├── LoadingSpinner.jsx
        │   └── ...
        └── pages/              # Page-level components
            ├── TranscriptInput.jsx
            ├── Results.jsx
            ├── Dashboard.jsx
            └── History.jsx
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Health check & app info |
| `GET` | `/api/config` | Returns the virtual token for the frontend |
| `POST` | `/api/transcript` | Submit a meeting transcript for AI analysis |
| `GET` | `/api/meetings` | Retrieve meeting history |
| `GET` | `/api/integrations/status` | Check integration connectivity status |

---

## 🛠️ Tech Stack

### Backend
- **FastAPI** — Async Python web framework
- **Google Gemini SDK** — AI model with function calling
- **aiosqlite** — Async SQLite for meeting storage
- **Pydantic** — Data validation and serialization

### Frontend
- **React 18** — UI library
- **Vite** — Build tool and dev server
- **React Router v6** — Client-side routing
- **Framer Motion** — Animations and transitions
- **React Icons** — Icon library

---

## 📝 License

This project is for educational and demonstration purposes.
