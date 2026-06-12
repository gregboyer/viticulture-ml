"""
Action recommender — wraps the RL model (or a heuristic baseline) and returns
ranked action suggestions for the current game state.

Right now this uses a rule-based heuristic. Swap out `_score_action` with
model inference once training is underway.
"""

from __future__ import annotations
from dataclasses import dataclass
from viticulture.game_state import GameState, ActionType, Season


@dataclass
class Recommendation:
    action_type: ActionType
    details: dict
    score: float
    explanation: str


def get_recommendations(state: GameState, top_n: int = 3) -> list[Recommendation]:
    """Return top_n ranked action recommendations for the current player."""
    player = state.current_player
    candidates = _generate_candidates(state)
    scored = [
        Recommendation(
            action_type=c["action_type"],
            details=c.get("details", {}),
            score=_score_action(c, state),
            explanation=c.get("explanation", ""),
        )
        for c in candidates
    ]
    scored.sort(key=lambda r: r.score, reverse=True)
    return scored[:top_n]


def _generate_candidates(state: GameState) -> list[dict]:
    """Generate all plausible actions for the current player in the current season."""
    player = state.current_player
    season = state.current_season
    candidates = []

    if player.workers > 0:
        if season in (Season.SPRING, Season.FALL):
            candidates.append({
                "action_type": ActionType.DRAW_VINE,
                "explanation": "Draw a vine card to expand planting options.",
            })
            candidates.append({
                "action_type": ActionType.DRAW_ORDER,
                "explanation": "Draw a wine order to plan cellar targets.",
            })

        if season == Season.SUMMER:
            if player.vine_cards:
                candidates.append({
                    "action_type": ActionType.PLANT_VINE,
                    "explanation": "Plant a vine to start building grape value.",
                })
            if len(player.structures) < len(["trellis", "irrigation", "windmill"]):
                candidates.append({
                    "action_type": ActionType.BUILD_STRUCTURE,
                    "explanation": "Build a structure to unlock planting or bonuses.",
                })
            candidates.append({
                "action_type": ActionType.DRAW_SUMMER_VISITOR,
                "explanation": "Draw a summer visitor for flexible action economy.",
            })
            candidates.append({
                "action_type": ActionType.GAIN_COINS,
                "details": {"amount": 1},
                "explanation": "Give a tour for 1 coin (weak but safe).",
            })

        if season == Season.WINTER:
            has_harvestable = any(v for f in player.fields for v in f.vines)
            if has_harvestable:
                candidates.append({
                    "action_type": ActionType.HARVEST_FIELD,
                    "explanation": "Harvest to convert vines into grapes.",
                })
            has_grapes = any(player.crush_pad["red"] + player.crush_pad["white"])
            if has_grapes:
                candidates.append({
                    "action_type": ActionType.MAKE_WINE,
                    "explanation": "Crush grapes into wine to fulfill orders.",
                })
            if player.order_cards and player.cellar:
                candidates.append({
                    "action_type": ActionType.FILL_ORDER,
                    "explanation": "Fill an order for VP and residual income.",
                })
            candidates.append({
                "action_type": ActionType.DRAW_WINTER_VISITOR,
                "explanation": "Draw a winter visitor for end-game VP potential.",
            })

    candidates.append({
        "action_type": ActionType.PASS,
        "explanation": "Pass this turn.",
    })

    return candidates


def _score_action(candidate: dict, state: GameState) -> float:
    """
    Heuristic scoring. Replace with model.predict(obs) once trained.
    Higher = better.
    """
    player = state.current_player
    action = candidate["action_type"]
    year = state.current_year

    weights = {
        ActionType.FILL_ORDER: 10.0,
        ActionType.MAKE_WINE: 8.0,
        ActionType.HARVEST_FIELD: 7.0,
        ActionType.PLANT_VINE: 6.0,
        ActionType.BUILD_STRUCTURE: 5.0,
        ActionType.DRAW_ORDER: 4.5,
        ActionType.DRAW_VINE: 4.0,
        ActionType.DRAW_SUMMER_VISITOR: 3.5,
        ActionType.DRAW_WINTER_VISITOR: 3.5,
        ActionType.PLAY_VISITOR: 3.0,
        ActionType.GAIN_COINS: 2.0,
        ActionType.PASS: 0.5,
    }

    base = weights.get(action, 1.0)

    # Urgency modifiers
    if action == ActionType.FILL_ORDER and player.victory_points >= 20:
        base += 3.0  # closing out the game
    if action == ActionType.BUILD_STRUCTURE and year == 1:
        base += 1.5  # early structures compound
    if action == ActionType.PLANT_VINE and not player.vine_cards:
        base -= 3.0  # can't plant without cards

    return base + (state.current_year * 0.1)  # slight urgency as game progresses
