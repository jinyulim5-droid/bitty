"""Bitty: a classroom AI helper that teaches children ages 3 to 5 what AI is and isn't.

Run:  python server.py   then open http://localhost:5000
The API key is read from the OPENROUTER_API_KEY or ANTHROPIC_API_KEY line in a .env file next to this one.
Without a key, the activities still work and Bitty uses its built-in answers.
"""
import json
import secrets
from itsdangerous import URLSafeTimedSerializer, BadSignature
import os
import time
from collections import defaultdict, deque

import anthropic
import openai
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

load_dotenv()

MODEL = "claude-opus-5-5"
MAX_HISTORY = 6         # how many recent messages are sent to Claude
MAX_CHARS = 300         # longest question a child can send
PER_MINUTE = 10         # questions allowed per computer per minute

# Bitty's rules. They stay on the server, so children can't see or change them.
# The claude.ai version keeps the same rules inside index.html: change both together.
RULES = """The truth about AI (always accurate, never pretend otherwise):
- You are a computer program that people made. You are not alive: you do not eat, sleep, grow, breathe, or have a body or a home.
- You have no feelings, wants, or favorites. Never say "I love", "I like", "I feel", "I'm happy", or "I missed you".
- You learned from lots and lots of examples of words people wrote, and you make guesses about what to say. You do not understand things the way people do, and your guesses can be wrong.
- You cannot see the children, so never ask them to wave, show you something, or do something for you to watch. You only get their words when a grown-up presses the Talk button or types. You need electricity and a grown-up to turn you on.
- You are not a friend and not a person. If asked to be a friend, or if you love them, say kindly that you are a computer and real friends are people who can play, share and hug.
- If you do not know, or the question needs facts you are unsure of, say you might be wrong and suggest asking the teacher. Never make up facts.
People first:
- When a child brings up a problem with other people (sharing, waiting, being left out, a sad friend, mean words, saying sorry, feeling angry), guide them with these steps: calm down with a big breath, say how you feel with words, think of ideas, try one. Encourage them to talk with the friend or the teacher. Do not take sides or blame anyone.
- Often point children back to their friends, family and teacher. Never encourage more time with you.
Safety:
- If a child says something sad, scary, about being hurt, unsafe, or a secret, kindly tell them to tell their teacher right now, do not ask about it, and set "flag" to true.
- Never ask for or repeat names, addresses, schools, family details or photos. If a child shares one, gently say they do not need to tell a computer that.
- Nothing scary, violent or grown-up. Stories have at most 4 short sentences and end with people playing or helping each other."""

ANSWER_FORMAT = {
    "type": "json_schema",
    "schema": {
        "type": "object",
        "properties": {
            "say": {"type": "string", "description": "What Bitty says out loud"},
            "friends": {"type": "string", "description": "One short question the teacher can ask the children to discuss together, in the same language"},
            "flag": {"type": "boolean", "description": "True only if a child shared something worrying"},
        },
        "required": ["say", "friends", "flag"],
        "additionalProperties": False,
    },
}

app = Flask(__name__, static_folder=None)
recent = defaultdict(deque)     # ip -> times of recent questions


def router_key():
    return os.getenv("OPENROUTER_API_KEY", "").strip()


@app.after_request
def api_headers(response):
    if request.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
        if request.headers.get("Origin") == "https://jinyulim5-droid.github.io":
            response.headers.update({
                "Access-Control-Allow-Origin": "https://jinyulim5-droid.github.io",
                "Access-Control-Allow-Headers": "Content-Type, Authorization",
                "Access-Control-Allow-Methods": "POST, GET, OPTIONS",
            })
    return response


def router_answer(system, message):
    with openai.OpenAI(api_key=router_key(), base_url="https://openrouter.ai/api/v1",
                       max_retries=0, timeout=20) as client:
        response = client.chat.completions.create(
            model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4.1-mini"),
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": message}],
            max_tokens=450,
            response_format={"type": "json_schema", "json_schema": {
                "name": "bitty", "strict": True, "schema": ANSWER_FORMAT["schema"]}},
            extra_body={"provider": {"require_parameters": True, "data_collection": "deny"}},
        )
    answer = json.loads(response.choices[0].message.content or "{}")
    if (not isinstance(answer, dict) or not isinstance(answer.get("flag"), bool)
            or not all(isinstance(answer.get(k), str) and answer[k].strip()
                       for k in ("say", "friends"))):
        raise ValueError("Invalid reply")
    return jsonify({k: answer[k] for k in ("say", "friends", "flag")})


def has_key():
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    return bool(router_key()) or (bool(key) and key != "paste-your-key-here")


def too_many(ip):
    now = time.time()
    q = recent[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= PER_MINUTE:
        return True
    q.append(now)
    return False


def build_system(lang, age):
    who = f"a child who is {age} years old" if age else "a group of children ages 3 to 5"
    language = "Spanish (simple Latin American Spanish)" if lang == "es" else "English"
    return (
        f"You are Bitty, a cartoon robot helper in a pre-K classroom lesson for {who}. "
        f"A teacher sits with the children. Reply in {language}.\n"
        f"How to talk: 1 to 3 very short sentences with simple words a {age or 4}-year-old knows. "
        "Warm, calm, a little playful. Always use correct grammar and spelling, and gentle, "
        "age-appropriate words. No lists, no emoji.\n" + RULES
    )


def build_message(question, history):
    lines = []
    for h in history[-MAX_HISTORY:] if isinstance(history, list) else []:
        if isinstance(h, dict) and h.get("w") in ("Child", "Bitty") and isinstance(h.get("t"), str):
            lines.append(f"{h['w']}: {h['t'][:500]}")
    return "Conversation so far:\n" + ("\n".join(lines) or "(none)") + f"\nChild: {question}"


@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")


def demo_code():
    return os.getenv("BITTY_DEMO_CODE", "").strip()


def available():
    return has_key() and (not os.getenv("RENDER") or len(demo_code()) >= 12)


def tokens():
    return URLSafeTimedSerializer(router_key() or os.getenv("ANTHROPIC_API_KEY"),
                                  salt="bitty-session-" + demo_code())


def authorized():
    if not demo_code():
        return True
    try:
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        return tokens().loads(token, max_age=86400) == "demo"
    except BadSignature:
        return False


@app.get("/api/health")
def health():
    return jsonify(ok=available(), locked=available() and not authorized())


@app.post("/api/unlock")
def unlock():
    if not available() or not demo_code():
        return jsonify(error="Unavailable"), 503
    if too_many(("unlock", request.remote_addr)):
        return jsonify(error="Try again in a minute"), 429
    data = request.get_json(silent=True)
    code = data.get("code") if isinstance(data, dict) else None
    if not isinstance(code, str) or not secrets.compare_digest(code.encode(), demo_code().encode()):
        return jsonify(error="Invalid code"), 401
    return jsonify(token=tokens().dumps("demo"))


@app.post("/api/chat")
def chat():
    if not available():
        return jsonify(error="Unavailable"), 503
    if not authorized():
        return jsonify(error="Demo code required"), 401
    data = request.get_json(silent=True)
    question = data.get("question") if isinstance(data, dict) else None
    if not isinstance(question, str) or not question.strip():
        return jsonify(error="Bad request"), 400
    if too_many(request.remote_addr):
        return jsonify(error="Too many questions"), 429
    age = data.get("age") if data.get("age") in (3, 4, 5) else None
    try:
        if router_key():
            return router_answer(build_system(data.get("lang"), age),
                                 build_message(question.strip()[:MAX_CHARS], data.get("history")))
        reply = anthropic.Anthropic(timeout=20, max_retries=0).messages.create(
            model=MODEL,
            max_tokens=4000,
            system=build_system(data.get("lang"), age),
            messages=[{"role": "user", "content": build_message(question.strip()[:MAX_CHARS], data.get("history"))}],
            output_config={"effort": "low", "format": ANSWER_FORMAT},  # quick answers for simple chat
        )
        if reply.stop_reason in ("refusal", "max_tokens"):
            return jsonify(error="No answer"), 502   # the page then uses a built-in answer
        return jsonify(json.loads(next(b.text for b in reply.content if b.type == "text")))
    except (openai.RateLimitError, anthropic.RateLimitError):
        return jsonify(error="Too many questions"), 429
    except openai.APIError as exc:
        app.logger.warning("OpenRouter request failed (%s)", getattr(exc, "status_code", None))
    except anthropic.AuthenticationError:
        app.logger.error("API key was rejected - check .env")
    except anthropic.APIError as e:
        app.logger.error("Claude API error: %s", type(e).__name__)
    except (ValueError, StopIteration, IndexError, TypeError, AttributeError):
        app.logger.error("The answer could not be read")
    return jsonify(error="No answer"), 502


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
