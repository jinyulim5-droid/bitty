# Bitty

A classroom AI helper for children **ages 3 to 5**, used together with a grown-up. Bitty teaches what AI is and isn't, and helps children practice getting along with each other.

Bitty is part of **Young Minds & Machines**, a proposed pre-K curriculum on AI and relationships. It is a prototype and has not yet been tested in classrooms.

**Try it:** https://jinyulim5-droid.github.io/bitty/

This web version uses built-in answers. Live AI answers need the steps in "Run it on your computer" below.

## What children can do

| Activity | What it teaches |
| --- | --- |
| Ask Bitty | AI is a computer program. It is not alive, has no feelings, and can be wrong. |
| Alive or not? | How to tell living things from machines |
| Teach Bitty | Computers learn from examples that people show them |
| Catch the mistake | Computers can sound sure and still be wrong, so check with a grown-up |
| Friend problems | Four steps: calm down, say how you feel, think of ideas, try one |
| Tech choices | When to use technology, when to stop, and when to ask a grown-up |

Everything is available in English and Spanish.

## How Bitty keeps people first

- A grown-up starts each session and chooses 5, 10, or 15 minutes. Bitty says goodbye when time is up.
- After every four questions, Bitty pauses so children can talk with a friend.
- Bitty says it is a computer and never claims to be a friend.
- Bitty never asks for names or contact details, and this app does not save chats.
- If a child says something worrying, Bitty tells them to talk to their teacher and shows the teacher an alert.

## Run it on your computer

You need Python 3.10 or later. An API key is optional: without one, every activity works and Bitty uses its built-in answers.

1. Open this folder in a terminal.
2. Make a virtual environment:
   - Mac/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
3. Install the packages: `pip install -r requirements.txt`
4. For live AI answers, copy `.env.example` to a new file named `.env` and set `OPENROUTER_API_KEY` in that private file. OpenRouter takes priority over the optional Anthropic key. Restart the server after changes.
5. Start the server: `python server.py`
6. Open http://localhost:5000

Stop the server with Ctrl+C. Bitty speaks with your browser's own voice. The Talk button works only in the claude.ai version.

## Publish live chat

GitHub Pages serves only the web page. Deploy this project to a Python web host with HTTPS.
Install with `pip install -r requirements.txt` and start with
`gunicorn --bind 0.0.0.0:$PORT server:app`. Set `OPENROUTER_API_KEY` in the host's secret settings.
On Render, deploy the included render.yaml blueprint with a private OPENROUTER_API_KEY and a separate random BITTY_DEMO_CODE of at least 12 characters. Share only the demo code with instructors through a private channel. Enter it in Ask Bitty once per tab. The session expires after 24 hours or when the code changes. Render chat stays disabled if the code is missing or too short.

The default model is `openai/gpt-4.1-mini`. Override it with `OPENROUTER_MODEL` for another model with structured outputs.
Use the hosted URL directly, or set `publicServer` in index.html to its HTTPS origin without a trailing slash and publish index.html to GitHub Pages.
The local page always uses its own server. A positive /api/health result checks configuration only.

Before public use, configure spending limits and access controls on the host. The browser origin check and per-process rate limit cannot prevent direct API use. Use made-up questions for demos. Review provider privacy settings and classroom consent requirements before any use with children.

Run offline tests with `python -m unittest test_chat`.

## Files

| File | What it does |
| --- | --- |
| `index.html` | The page children see, with all the activities. The same file runs on GitHub Pages and on claude.ai. |
| `server.py` | Reads private settings and sends questions to OpenRouter or Claude |
| `requirements.txt` | Python packages |
| `.nojekyll` | Tells GitHub Pages to show the page as it is |
| `.env.example` | Template for your own `.env` file |

## Safety notes

- Never put the API key in `index.html` or commit `.env` to GitHub.
- With live answers on, questions and up to six prior messages are sent to OpenRouter and its model provider, or directly to Anthropic if configured to get a reply. A grown-up should make sure children don't share personal information.
- AI answers can be wrong. Keep a grown-up with the children the whole time, and test Bitty before using it in a classroom.
