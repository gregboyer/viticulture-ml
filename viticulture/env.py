"""Viticulture game environment following the Gymnasium interface."""

import gymnasium as gym
from gymnasium import spaces
import numpy as np
from typing import Any


class ViticultureEnv(gym.Env):
    """
    Multi-player Viticulture environment.

    Observation space and action space are placeholders — fill in as game
    rules are encoded. Start with a 2-player game and expand from there.
    """

    metadata = {"render_modes": ["human"]}

    def __init__(self, num_players: int = 2, render_mode: str | None = None):
        super().__init__()
        self.num_players = num_players
        self.render_mode = render_mode

        # TODO: define proper observation and action spaces once game state is modeled
        self.observation_space = spaces.Dict({
            "current_player": spaces.Discrete(num_players),
            # placeholder — replace with full game state
            "state": spaces.Box(low=0, high=255, shape=(128,), dtype=np.float32),
        })
        self.action_space = spaces.Discrete(64)  # placeholder

        self.state = None

    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        self.state = self._init_game_state()
        obs = self._get_obs()
        return obs, {}

    def step(self, action: int):
        assert self.state is not None, "Call reset() before step()"
        # TODO: apply action to game state
        obs = self._get_obs()
        reward = self._compute_reward()
        terminated = self._is_terminal()
        return obs, reward, terminated, False, {}

    def render(self):
        if self.render_mode == "human":
            print(self.state)

    # ------------------------------------------------------------------
    def _init_game_state(self) -> dict:
        return {"players": [{} for _ in range(self.num_players)], "season": "spring", "year": 1}

    def _get_obs(self) -> dict:
        return {
            "current_player": 0,
            "state": np.zeros(128, dtype=np.float32),
        }

    def _compute_reward(self) -> float:
        return 0.0

    def _is_terminal(self) -> bool:
        return False
