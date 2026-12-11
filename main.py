"""
KEERAWI BINGO – shared game state API
Deploy on Render/Railway. Bot writes, Web App reads.
"""
from __future__ import annotations

import os
import time
from typing import Any, Dict, List, Optional, Set

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

API_SECRET = os.getenv("API_SECRET", "keerawi-change-me").strip()
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*").split(",")

app = FastAPI(title="KEERAWI BINGO API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in ALLOWED_ORIGINS] or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GameState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.round_id: int = 0
        self.running: bool = False
        self.called: List[int] = []
        self.sold: Dict[int, int] = {}  # card_id -> user_id
        self.players: Set[int] = set()
        self.pot: float = 0.0
        self.stake: float = 10.0
        self.last_call: Optional[int] = None
        self.updated_at: float = time.time()
        self.message: str = ""

    def touch(self):
        self.updated_at = time.time()

    def public(self) -> dict:
        return {
            "round_id": self.round_id,
            "running": self.running,
            "called": list(self.called),
            "last_call": self.last_call,
            "called_count": len(self.called),
            "players": len(self.players),
            "sold_count": len(self.sold),
            "sold_cards": sorted(self.sold.keys()),
            "pot": self.pot,
            "stake": self.stake,
            "message": self.message,
            "updated_at": self.updated_at,
        }


state = GameState()


def check_secret(x_api_key: Optional[str] = None, authorization: Optional[str] = None):
    token = (x_api_key or "").strip()
    if not token and authorization:
        if authorization.lower().startswith("bearer "):
            token = authorization[7:].strip()
        else:
            token = authorization.strip()
    if not API_SECRET or token != API_SECRET:
        raise HTTPException(status_code=401, detail="Invalid API secret")


class CallIn(BaseModel):
    number: int = Field(..., ge=1, le=75)
    round_id: Optional[int] = None


class StartIn(BaseModel):
    round_id: int = 1
    pot: float = 0
    stake: float = 10
    players: Optional[List[int]] = None


class BuyIn(BaseModel):
    card_id: int = Field(..., ge=1, le=600)
    user_id: int


class MessageIn(BaseModel):
    message: str = ""


@app.get("/")
def root():
    return {"ok": True, "service": "KEERAWI BINGO API", "docs": "/docs"}


@app.get("/api/state")
def get_state():
    """Public – Web App polls this."""
    return state.public()


@app.get("/api/health")
def health():
    return {"ok": True, "ts": time.time()}


@app.post("/api/start")
def api_start(
    body: StartIn,
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    state.round_id = body.round_id
    state.running = True
    state.called = []
    state.last_call = None
    state.pot = body.pot
    state.stake = body.stake
    if body.players:
        state.players = set(body.players)
    state.message = f"Round {state.round_id} started"
    state.touch()
    return state.public()


@app.post("/api/call")
def api_call(
    body: CallIn,
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    n = body.number
    if n not in state.called:
        state.called.append(n)
    state.last_call = n
    state.running = True
    if body.round_id:
        state.round_id = body.round_id
    state.message = f"Called {n}"
    state.touch()
    return state.public()


@app.post("/api/buy")
def api_buy(
    body: BuyIn,
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    state.sold[body.card_id] = body.user_id
    state.players.add(body.user_id)
    state.pot = len(state.sold) * state.stake
    state.touch()
    return state.public()


@app.post("/api/reset")
def api_reset(
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    state.reset()
    state.message = "Reset"
    state.touch()
    return state.public()


@app.post("/api/end")
def api_end(
    body: MessageIn = MessageIn(),
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    state.running = False
    state.message = body.message or "Round ended"
    state.touch()
    return state.public()


@app.post("/api/message")
def api_message(
    body: MessageIn,
    x_api_key: Optional[str] = Header(None),
    authorization: Optional[str] = Header(None),
):
    check_secret(x_api_key, authorization)
    state.message = body.message
    state.touch()
    return state.public()
