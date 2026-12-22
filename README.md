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
| Feeling faces | Practice naming emotions and asking someone how they feel |
| Talk, read, play | Families share a story in their home language and act it out together |
| Friend problems | Four steps: calm down, say how you feel, think of ideas, try one |
| Tech choices | When to use technology, when to stop, and when to ask a grown-up |

Everything is available in English and Spanish.

## How Bitty keeps people first

- A grown-up answers a short arithmetic question and selects 5, 10, 15 or 20 minutes. This discourages preschoolers from changing settings but cannot verify age or ongoing supervision. Bitty says goodbye when time is up.
- After every four questions, Bitty pauses so children can talk with a friend.
- Bitty says it is a computer and never claims to be a friend.
- Bitty clears the on-screen conversation at session end. Stop and play ends the timer early and suggests an activity away from the screen.
- When Bitty detects a worrying message, Bitty tells them to talk to their teacher and shows the teacher an alert.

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

Stop the server with Ctrl+C. Bitty speaks with your browser's own voice. A grown-up can enable Talk on supported browsers over HTTPS or localhost. Speech recognition may send audio to a browser service. Review the transcript before pressing Ask. Typing and preset questions remain available.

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
- With live answers on, only the current question and lesson settings are sent to OpenRouter and its model provider, or directly to Anthropic if configured to get a reply. External providers may retain data. Local filters mask some private or concerning phrases before sending but can miss others. Use fictional prompts with an adult.
- AI answers can be wrong. Keep a grown-up with the children the whole time, and test Bitty before using it in a classroom.
