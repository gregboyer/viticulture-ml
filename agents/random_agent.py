"""Baseline random agent — useful for sanity-checking the environment."""


class RandomAgent:
    def __init__(self, action_space):
        self.action_space = action_space

    def select_action(self, obs) -> int:
        return self.action_space.sample()
