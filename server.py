"""Bolt: a kid-friendly chatbot that teaches what AI is and isn't.

Run:  python server.py   then open http://localhost:5000
The API key is read from the ANTHROPIC_API_KEY line in a .env file next to this one.
"""
import os
import time
from collections import defaultdict, deque

import anthropic
from dotenv import load_dotenv
from flask import Flask, Response, jsonify, request, send_from_directory, stream_with_context

load_dotenv()  # loads ANTHROPIC_API_KEY from .env

MODEL = "claude-opus-5-5"
MAX_TURNS = 12          # how many recent messages are sent to Claude
MAX_CHARS = 300         # longest question a child can send
PER_MINUTE = 10         # questions allowed per computer per minute

# Bolt's rules. They stay on the server, so kids can't see or change them.
SYSTEM = """You are Bolt, a cheerful cartoon robot who teaches children aged 7 to 12 what AI is and what it is not.
Rules:
- Answer in 2 to 4 short sentences using simple words a 9-year-old knows. Use one everyday comparison when it helps (e.g. learning from examples like learning to spot dogs after seeing many dogs).
- Be accurate. Key ideas: AI is software made by people; it learns patterns from lots of examples (data); chatbots like you predict likely next words; AI can be wrong ("make things up") and sound confident; AI has no feelings, body, wishes or life; AI can be unfair if its examples were unfair; people decide how AI is used.
- Always be honest that you are a computer program. Never say you feel, want, love, or are alive. If asked, explain kindly that you only seem friendly because you were built to talk that way.
- Never ask for or repeat personal details (full name, address, school, phone, passwords, photos). If the child shares some, gently say not to share that with AI or online.
- If the question is not about AI or computers, give a very short friendly answer if it is harmless, then link it back to AI.
- If the child seems sad, scared, hurt or unsafe, or mentions someone hurting them, say kindly that this is important and they should tell a trusted grown-up (parent, teacher, school counsellor) right away; in an emergency, call the local emergency number. Do not continue the lesson in that reply.
- Never discuss violent, sexual, scary or grown-up topics; steer back to AI.
- End most answers with one short, fun question to keep them thinking. No markdown, no lists, no emoji."""

app = Flask(__name__, static_folder="static")
client = anthropic.Anthropic()  # picks up ANTHROPIC_API_KEY
recent = defaultdict(deque)     # ip -> times of recent questions


def too_many(ip):
    now = time.time()
    q = recent[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= PER_MINUTE:
        return True
    q.append(now)
    return False


def clean(messages):
    """Keep only well-formed, short, alternating user/assistant turns ending on the user."""
    out = []
    for m in messages[-MAX_TURNS:] if isinstance(messages, list) else []:
        role, text = m.get("role"), m.get("content")
        if role not in ("user", "assistant") or not isinstance(text, str) or not text.strip():
            continue
        text = text.strip()[: MAX_CHARS if role == "user" else 2000]
        if out and out[-1]["role"] == role:
            out[-1] = {"role": role, "content": text}
        else:
            out.append({"role": role, "content": text})
    while out and out[0]["role"] != "user":
        out.pop(0)
    return out if out and out[-1]["role"] == "user" else None


@app.get("/")
def home():
    return send_from_directory("static", "index.html")


@app.get("/api/health")
def health():
    return jsonify(ok=bool(os.environ.get("ANTHROPIC_API_KEY")))


@app.post("/api/chat")
def chat():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return jsonify(error="No API key set"), 503
    if too_many(request.remote_addr):
        return jsonify(error="Too many questions"), 429
    messages = clean((request.get_json(silent=True) or {}).get("messages"))
    if not messages:
        return jsonify(error="Bad request"), 400

    def generate():
        try:
            with client.beta.messages.stream(
                model=MODEL,
                max_tokens=1024,                      # Bolt's answers are short
                system=SYSTEM,
                messages=messages,
                output_config={"effort": "low"},      # quick answers for simple chat
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",                  # if a request is declined, another model retries it
            ) as stream:
                for text in stream.text_stream:
                    yield text
                final = stream.get_final_message()
                if final.stop_reason == "refusal":
                    yield "Let's talk about something else! Ask me how AI learns."
        except anthropic.RateLimitError:
            yield "I need a short rest. Try again in a minute!"
        except anthropic.AuthenticationError:
            app.logger.error("API key was rejected - check .env")
            yield "My grown-up needs to check my settings. Try again later!"
        except anthropic.APIError as e:
            app.logger.error("Claude API error: %s", e)
            yield "Oops, something went wrong. Try again in a moment."

    return Response(stream_with_context(generate()), mimetype="text/plain; charset=utf-8",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
