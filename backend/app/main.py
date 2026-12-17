import uuid

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.auth import current_user_id
from app.config import get_settings
from app.db import get_db
from app.models import Player

app = FastAPI(title="Level Up API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origin_list,
    allow_methods=["*"],
    allow_headers=["Authorization", "Content-Type", "X-Timezone"],
)


@app.get("/health")
def health(db: Session = Depends(get_db)) -> dict:
    """Liveness + database check. The boot screen calls this first to wake the server."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "version": app.version}


@app.get("/state")
def state(user_id: uuid.UUID = Depends(current_user_id), db: Session = Depends(get_db)) -> dict:
    """The player's game state. Milestone 1: only whether the account exists and has finished onboarding.
    Milestone 3 returns the full GameState (after day-end catch-up)."""
    player = db.get(Player, user_id)
    return {"userId": str(user_id), "onboarded": bool(player and player.onboarded)}
