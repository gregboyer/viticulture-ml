"""Core game state model for a live Viticulture session."""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import uuid


class Season(str, Enum):
    SPRING = "spring"
    SUMMER = "summer"
    FALL = "fall"
    WINTER = "winter"


class ActionType(str, Enum):
    # Worker placement
    PLACE_WORKER = "place_worker"
    RETRIEVE_WORKERS = "retrieve_workers"
    # Vineyard actions
    PLANT_VINE = "plant_vine"
    HARVEST_FIELD = "harvest_field"
    UPROOT = "uproot"
    # Winery actions
    MAKE_WINE = "make_wine"
    FILL_ORDER = "fill_order"
    # Card actions
    DRAW_SUMMER_VISITOR = "draw_summer_visitor"
    DRAW_WINTER_VISITOR = "draw_winter_visitor"
    PLAY_VISITOR = "play_visitor"
    DRAW_VINE = "draw_vine"
    DRAW_ORDER = "draw_order"
    # Building
    BUILD_STRUCTURE = "build_structure"
    # Other
    SELL_GRAPES = "sell_grapes"
    GAIN_COINS = "gain_coins"
    PASS = "pass"


WORKER_PLACEMENT_SLOTS = {
    Season.SPRING: ["draw_vine_1", "draw_vine_2", "draw_order_1", "draw_order_2", "bonus_spring"],
    Season.SUMMER: [
        "plant_vine", "give_tour", "build_structure", "play_summer_visitor",
        "sell_grapes", "draw_summer_visitor", "bonus_summer",
    ],
    Season.FALL: ["draw_summer_visitor_fall", "draw_winter_visitor_fall", "bonus_fall"],
    Season.WINTER: [
        "harvest_field", "train_worker", "play_winter_visitor", "make_wine",
        "fill_order", "age_wine", "bonus_winter",
    ],
}

STRUCTURES = {
    "trellis": 2,
    "irrigation": 3,
    "yoke": 2,
    "windmill": 5,
    "cottage": 4,
    "wine_cave": 6,
    "medium_cellar": 4,
    "large_cellar": 6,
}


@dataclass
class Field:
    id: int  # 1, 2, or 3
    value: int  # 5, 6, or 7 lire if sold
    vines: list[str] = field(default_factory=list)
    harvested: bool = False


@dataclass
class PlayerState:
    name: str
    victory_points: int = 0
    coins: int = 0
    workers: int = 2          # workers available to place
    total_workers: int = 2
    grande_worker_available: bool = True
    structures: list[str] = field(default_factory=list)
    vine_cards: list[str] = field(default_factory=list)
    summer_visitor_cards: list[str] = field(default_factory=list)
    winter_visitor_cards: list[str] = field(default_factory=list)
    order_cards: list[str] = field(default_factory=list)
    fields: list[Field] = field(default_factory=lambda: [Field(1, 5), Field(2, 6), Field(3, 7)])
    crush_pad: dict[str, list[int]] = field(default_factory=lambda: {"red": [], "white": []})
    cellar: dict[str, list[int]] = field(default_factory=lambda: {
        "red": [], "white": [], "rose": [], "sparkling": []
    })
    residual_payments: int = 0


@dataclass
class Move:
    player_name: str
    season: Season
    year: int
    action_type: ActionType
    details: dict = field(default_factory=dict)
    was_recommended: bool = False  # whether this matched the model's top suggestion
    turn_number: int = 0


@dataclass
class GameState:
    game_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    players: list[PlayerState] = field(default_factory=list)
    current_player_index: int = 0
    current_season: Season = Season.SPRING
    current_year: int = 1
    turn_number: int = 0
    move_history: list[Move] = field(default_factory=list)
    worker_placement: dict[str, list[str]] = field(default_factory=dict)  # slot -> [player_names]
    game_over: bool = False
    winner: Optional[str] = None

    @property
    def current_player(self) -> PlayerState:
        return self.players[self.current_player_index]

    def advance_turn(self):
        self.turn_number += 1
        # Advance to next player, cycling through seasons/years
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
        if self.current_player_index == 0:
            self._advance_season()

    def _advance_season(self):
        seasons = list(Season)
        idx = seasons.index(self.current_season)
        if idx < len(seasons) - 1:
            self.current_season = seasons[idx + 1]
        else:
            self.current_season = Season.SPRING
            self.current_year += 1
            # Check win condition (25 VP)
            for p in self.players:
                if p.victory_points >= 25:
                    self.game_over = True
                    self.winner = max(self.players, key=lambda x: x.victory_points).name
