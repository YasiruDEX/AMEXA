"""AMEXA entrypoint: POST /chat on port 8000, plus the lunch/tea scheduler in the background."""
import logging
import os
from contextlib import asynccontextmanager
from typing import Any, Dict, List, Optional

import uvicorn
import html
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

import agent
import persona

log = logging.getLogger("break-bot")


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    response: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    sched = agent.schedule(background=True) if agent.WEBHOOK_URL else None
    if not sched:
        log.warning("GOOGLE_CHAT_WEBHOOK_URL not set; scheduler disabled")
    yield
    if sched:
        sched.shutdown(wait=False)


__version__ = (Path(__file__).with_name("VERSION").read_text().strip()
               if Path(__file__).with_name("VERSION").exists() else "dev")
app = FastAPI(title="AMEXA", version=__version__, lifespan=lifespan)


def schedule_summary() -> str:
    return (f"Lunch at {agent.LUNCH_TIMES}, tea at {agent.TEA_TIMES} "
            f"({agent.SCHEDULE_DAYS}, {agent.TIMEZONE}). Vibe: {agent.VIBE}.")


def chat_reply(message: str) -> str:
    """Keyword-based replies (no AI): send lunch/tea, menu questions, schedule."""
    text = message.lower()
    for kind in ("lunch", "tea"):
        if kind in text and any(w in text for w in ("send", "trigger", "post", "now")):
            agent.run_break(kind)
            return f"Posted a {kind} message to the group ✅"
    if any(w in text for w in ("when", "what time", "schedule")):
        return schedule_summary()
    asked = [k for k in ("breakfast", "juice", "lunch", "tea") if k in text]
    if any(w in text for w in ("menu", "food", "eat")) and not asked:
        asked = ["breakfast", "juice", "lunch", "tea"]
    if asked:
        return "\n".join(agent.answer_question(k) for k in asked)
    return ("I only do food, machanla. Try 'what's for lunch?', 'any juice today?', "
            "'send tea now' or 'when is lunch?'.")


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    try:
        reply = chat_reply(req.message)
    except Exception as e:
        log.exception("chat failed")
        reply = f"Sorry, something went wrong: {e}"
    return ChatResponse(response=reply)


@app.get("/ask", response_class=HTMLResponse)
def ask(q: str) -> HTMLResponse:
    """Morning-button target: answers 'what's for breakfast/lunch/tea, any juice?' from the sheet."""
    if not agent.is_question(q):
        raise HTTPException(status_code=400, detail="unknown question")
    answer = agent.ask(q).replace("*", "")
    note = "Posted in the group too." if agent.ASK_POST_TO_GROUP else ""
    return HTMLResponse(
        "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(persona.BOT_NAME)}</title>"
        "<body style='font-family:system-ui;display:grid;place-items:center;min-height:90vh;margin:0 16px'>"
        f"<div style='text-align:center'><h2 style='white-space:pre-line'>{html.escape(answer)}</h2><p style='color:#666'>{note}</p></div>")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "version": __version__}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
