# Bolt: a kid-friendly AI explainer

A chatbot for ages 7 to 12 that teaches what AI is and what it isn't.

```
bolt-ai/
  server.py          holds the API key and Bolt's rules, talks to Claude
  static/index.html  the page kids see (chat, starter questions, "AI or not?" game)
  requirements.txt   Python packages
  .env.example       copy to .env and put your key in it
  .gitignore         keeps .env (your key) out of git
```

## Run it (VS Code)

1. Open the `bolt-ai` folder in VS Code (File > Open Folder).
2. Open the terminal (Terminal > New Terminal) and make a virtual environment:
   - Mac/Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
3. Install packages: `pip install -r requirements.txt`
4. Copy `.env.example` to a new file named `.env` and replace `paste-your-key-here` with your API key.
5. Start the server: `python server.py`
6. Open http://localhost:5000 in your browser. The chat header should say "Live chat".

Stop the server with Ctrl+C.

## Things you can change in server.py

- `SYSTEM`: Bolt's personality and safety rules.
- `MODEL`: which Claude model answers.
- `PER_MINUTE`: how many questions one computer can send per minute (keeps costs down).
- `MAX_CHARS`: the longest question a child can type.

## Safety notes

- Never put the key in `index.html` or commit `.env` to GitHub.
- The page blocks messages that look like an address, phone number, email or school name before they are sent.
- AI answers can still be wrong. Test Bolt with tricky questions before kids use it, and have an adult nearby for younger children.

## The claude.ai version

`claude-artifact/index.html` is the first version, made to run as a claude.ai artifact. It asks Claude through claude.ai instead of through `server.py`, so outside claude.ai it only gives the ready-made answers.
