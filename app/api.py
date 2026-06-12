"""FastAPI backend for the Viticulture companion app."""

from __future__ import annotations
import uuid
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from viticulture.game_state import GameState, PlayerState, Move, ActionType, Season, Field
from agents.recommender import get_recommendations, Recommendation

app = FastAPI(title="Viticulture Companion")

# In-memory game store (one active game at a time for now)
_games: dict[str, GameState] = {}


# ── Request / Response models ──────────────────────────────────────────────────

class CreateGameRequest(BaseModel):
    player_names: list[str]
    starting_coins: int = 4  # standard Viticulture starting coins

class RecordMoveRequest(BaseModel):
    game_id: str
    action_type: ActionType
    details: dict = {}
    was_recommended: bool = False

class UpdatePlayerRequest(BaseModel):
    game_id: str
    player_name: str
    victory_points: Optional[int] = None
    coins: Optional[int] = None
    workers: Optional[int] = None
    structures: Optional[list[str]] = None
    vine_cards: Optional[list[str]] = None
    order_cards: Optional[list[str]] = None
    summer_visitor_cards: Optional[list[str]] = None
    winter_visitor_cards: Optional[list[str]] = None

class AdvanceTurnRequest(BaseModel):
    game_id: str


# ── Serialization helpers ──────────────────────────────────────────────────────

def _serialize_player(p: PlayerState) -> dict:
    return {
        "name": p.name,
        "victory_points": p.victory_points,
        "coins": p.coins,
        "workers": p.workers,
        "total_workers": p.total_workers,
        "grande_worker_available": p.grande_worker_available,
        "structures": p.structures,
        "vine_cards": p.vine_cards,
        "summer_visitor_cards": p.summer_visitor_cards,
        "winter_visitor_cards": p.winter_visitor_cards,
        "order_cards": p.order_cards,
        "fields": [{"id": f.id, "value": f.value, "vines": f.vines, "harvested": f.harvested} for f in p.fields],
        "crush_pad": p.crush_pad,
        "cellar": p.cellar,
        "residual_payments": p.residual_payments,
    }

def _serialize_game(g: GameState) -> dict:
    return {
        "game_id": g.game_id,
        "current_player": g.current_player.name,
        "current_season": g.current_season.value,
        "current_year": g.current_year,
        "turn_number": g.turn_number,
        "game_over": g.game_over,
        "winner": g.winner,
        "players": [_serialize_player(p) for p in g.players],
        "move_history": [
            {
                "player_name": m.player_name,
                "season": m.season.value,
                "year": m.year,
                "action_type": m.action_type.value,
                "details": m.details,
                "was_recommended": m.was_recommended,
                "turn_number": m.turn_number,
            }
            for m in g.move_history
        ],
    }

def _serialize_rec(r: Recommendation) -> dict:
    return {
        "action_type": r.action_type.value,
        "details": r.details,
        "score": round(r.score, 2),
        "explanation": r.explanation,
    }


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/")
def index():
    return FileResponse("app/templates/index.html")


@app.post("/games")
def create_game(req: CreateGameRequest):
    if len(req.player_names) < 2:
        raise HTTPException(400, "Viticulture requires at least 2 players.")
    if len(req.player_names) > 6:
        raise HTTPException(400, "Viticulture supports at most 6 players.")

    players = [PlayerState(name=name, coins=req.starting_coins) for name in req.player_names]
    game = GameState(players=players)
    _games[game.game_id] = game
    return {"game_id": game.game_id, "game": _serialize_game(game)}


@app.get("/games/{game_id}")
def get_game(game_id: str):
    game = _games.get(game_id)
    if not game:
        raise HTTPException(404, "Game not found.")
    return _serialize_game(game)


@app.get("/games/{game_id}/recommendations")
def recommendations(game_id: str, top_n: int = 3):
    game = _games.get(game_id)
    if not game:
        raise HTTPException(404, "Game not found.")
    recs = get_recommendations(game, top_n=top_n)
    return {
        "player": game.current_player.name,
        "season": game.current_season.value,
        "year": game.current_year,
        "recommendations": [_serialize_rec(r) for r in recs],
    }


@app.post("/games/move")
def record_move(req: RecordMoveRequest):
    game = _games.get(req.game_id)
    if not game:
        raise HTTPException(404, "Game not found.")

    move = Move(
        player_name=game.current_player.name,
        season=game.current_season,
        year=game.current_year,
        action_type=req.action_type,
        details=req.details,
        was_recommended=req.was_recommended,
        turn_number=game.turn_number,
    )
    game.move_history.append(move)
    return {"recorded": True, "move": move.action_type.value}


@app.post("/games/advance")
def advance_turn(req: AdvanceTurnRequest):
    game = _games.get(req.game_id)
    if not game:
        raise HTTPException(404, "Game not found.")
    game.advance_turn()
    recs = get_recommendations(game, top_n=3)
    return {
        "game": _serialize_game(game),
        "recommendations": [_serialize_rec(r) for r in recs],
    }


@app.patch("/games/player")
def update_player(req: UpdatePlayerRequest):
    game = _games.get(req.game_id)
    if not game:
        raise HTTPException(404, "Game not found.")
    player = next((p for p in game.players if p.name == req.player_name), None)
    if not player:
        raise HTTPException(404, "Player not found.")

    if req.victory_points is not None:
        player.victory_points = req.victory_points
    if req.coins is not None:
        player.coins = req.coins
    if req.workers is not None:
        player.workers = req.workers
    if req.structures is not None:
        player.structures = req.structures
    if req.vine_cards is not None:
        player.vine_cards = req.vine_cards
    if req.order_cards is not None:
        player.order_cards = req.order_cards
    if req.summer_visitor_cards is not None:
        player.summer_visitor_cards = req.summer_visitor_cards
    if req.winter_visitor_cards is not None:
        player.winter_visitor_cards = req.winter_visitor_cards

    return {"player": _serialize_player(player)}


@app.get("/games/{game_id}/history")
def move_history(game_id: str):
    game = _games.get(game_id)
    if not game:
        raise HTTPException(404, "Game not found.")
    return _serialize_game(game)["move_history"]


@app.get("/meta/actions")
def list_actions():
    return {"actions": [a.value for a in ActionType]}
