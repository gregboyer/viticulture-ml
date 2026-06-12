"""Entry point for training an RL agent against the Viticulture environment."""

import argparse
from viticulture.env import ViticultureEnv
from agents.random_agent import RandomAgent


def run_random_baseline(episodes: int = 100):
    env = ViticultureEnv(num_players=2)
    agent = RandomAgent(env.action_space)

    for ep in range(episodes):
        obs, _ = env.reset()
        done = False
        total_reward = 0.0
        steps = 0

        while not done:
            action = agent.select_action(obs)
            obs, reward, terminated, truncated, _ = env.step(action)
            total_reward += reward
            done = terminated or truncated
            steps += 1

            if steps > 1000:  # safety cap until termination logic is implemented
                break

        if (ep + 1) % 10 == 0:
            print(f"Episode {ep + 1}/{episodes} — reward: {total_reward:.2f}  steps: {steps}")

    env.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--episodes", type=int, default=100)
    args = parser.parse_args()
    run_random_baseline(args.episodes)
