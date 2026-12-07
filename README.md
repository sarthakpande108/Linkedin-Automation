# LinkedIn Content Research Agent

A Python workflow that researches Indian market news, drafts a LinkedIn post with Gemini, and emails the draft for human review.

This repository contains several prototypes. The maintained root workflow is described below; the nested `linkedin-bot/` directory is a separate LangGraph starter scaffold.

## Architecture

```text
Tavily Search
    |
    v
LangGraph: search_news
    |
    v
Gemini: summarize_topic
    |
    v
Gemini: linkedin_post
    |
    v
Email draft to reviewer
    |
    v
Flask approval page (local preview)
    |
    v
Publishing adapter (not implemented)
```

The current publishing adapter intentionally raises `NotImplementedError`. The approval endpoint does not publish to LinkedIn. A real publishing integration requires an authorised LinkedIn application, appropriate permissions, and a tested API implementation.

## Requirements

- Python 3.10+
- Tavily API key
- Google AI Studio API key
- Gmail app password if you want to send the review email

## Setup

```bash
git clone https://github.com/sarthakpande108/Linkedin-Automation.git
cd Linkedin-Automation
python -m venv .venv
```

Activate the virtual environment, then install dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

python -m pip install -r requirements.txt
cp .env.example .env
```

Set real credentials only in your local `.env` file. Never commit that file.

| Variable | Purpose |
|---|---|
| `TAVILY_API_KEY` | Search provider |
| `GOOGLE_API_KEY` | Gemini generation |
| `EMAIL_APP_PASSWORD` | Gmail SMTP app password |
| `EMAIL_SENDER` | Sender mailbox |
| `EMAIL_RECIPIENT` | Draft recipient |
| `APPROVAL_BASE_URL` | Approval-page URL; defaults to localhost |
| `LANGCHAIN_TRACING_V2` | Set to `true` to enable LangSmith tracing |
| `LANGCHAIN_API_KEY` | LangSmith API key |
| `LANGCHAIN_PROJECT` | Trace project name |

## Run

Generate a draft and send it for review:

```bash
python linkedin_post.py
```

In a second terminal, start the local approval preview:

```bash
python server.py
```

The default approval URL points to `127.0.0.1`; it is suitable only when the reviewer can reach that machine. Configure `APPROVAL_BASE_URL` if you expose the service through a trusted, secured endpoint. Do not expose the development Flask server directly to the public internet.

The approval page currently records an approval attempt but returns HTTP 501 because LinkedIn publishing is not implemented. It never claims that a post was published.

## LangSmith trace example

With tracing enabled, a run is expected to show the following graph execution:

```text
linkedin-content-agent
└── LangGraph
    ├── search_news       (Tavily request)
    ├── summarize_topic   (Gemini generation)
    └── linkedin_post     (Gemini generation)
```

This is the expected trace structure, not a captured production trace. Inspect actual inputs, outputs, token usage, and latency in your LangSmith project. Avoid sending credentials or sensitive personal data in trace metadata.

## Tests

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests cover the approval flow and verify that the application does not falsely report a LinkedIn publication.

## Repository layout

- `linkedin_post.py`: market-news research and post-generation graph
- `send_email.py`: email delivery for human review
- `server.py`: local approval preview endpoint
- `linkedin_post_utils.py`: explicit publishing-adapter boundary
- `main.py`: separate command-line research/Q&A prototype
- `linkedin-bot/`: separate LangGraph starter scaffold

## Security

- Keep API keys in environment variables; `.env` is ignored by Git.
- Rotate any credential that has ever been committed.
- Use HTTPS and authentication before exposing an approval endpoint.
- Do not collect LinkedIn passwords, session cookies, or user access tokens outside an authorised OAuth flow.
- The project does not currently publish posts to LinkedIn.
