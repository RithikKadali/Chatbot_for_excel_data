"""Chat endpoint with per-conversation memory."""
from __future__ import annotations

import uuid
from collections import defaultdict, deque
from typing import Deque

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.chatbot.agent import ask

router = APIRouter(prefix="/chat", tags=["chat"])

# Per-chat sliding window of the last N messages (~10 turns).
# Swap for Redis / Postgres in production.
_MAX_MESSAGES = 20
_history: dict[str, Deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=_MAX_MESSAGES))


class ChatRequest(BaseModel):
    chat_id: str | None = Field(default=None, description="Conversation id; generated if omitted")
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    chat_id: str
    reply: str


@router.post("", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    chat_id = req.chat_id or str(uuid.uuid4())
    history = _history[chat_id]

    # Pass PRIOR history (not the current message) to the agent.
    reply = ask(req.message, history=list(history))

    history.append({"role": "user", "content": req.message})
    history.append({"role": "assistant", "content": reply})
    return ChatResponse(chat_id=chat_id, reply=reply)


@router.get("/{chat_id}")
def get_history(chat_id: str) -> dict:
    return {"chat_id": chat_id, "messages": list(_history.get(chat_id, []))}


@router.delete("/{chat_id}")
def clear_history(chat_id: str) -> dict:
    _history.pop(chat_id, None)
    return {"chat_id": chat_id, "cleared": True}
