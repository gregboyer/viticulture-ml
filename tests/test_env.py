"""Basic sanity tests for the Viticulture environment."""

import numpy as np
import pytest
from viticulture.env import ViticultureEnv


def test_reset_returns_valid_obs():
    env = ViticultureEnv()
    obs, info = env.reset(seed=42)
    assert "current_player" in obs
    assert "state" in obs
    assert obs["state"].shape == (128,)


def test_step_returns_correct_structure():
    env = ViticultureEnv()
    env.reset(seed=0)
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)


def test_action_space_sample():
    env = ViticultureEnv()
    for _ in range(20):
        assert env.action_space.sample() in env.action_space
