# viticulture-ml

Reinforcement learning agent for the board game [Viticulture](https://stonemaiergames.com/games/viticulture/).

## Project structure

```
viticulture/    # game environment (Gymnasium-compatible)
agents/         # RL agents (random baseline, PPO, etc.)
training/       # training entry points and configs
tests/          # environment and agent tests
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the random baseline

```bash
python -m training.train --episodes 100
```

## Run tests

```bash
pytest tests/
```

## Roadmap

- [ ] Encode full game state (workers, cards, VP track, seasons)
- [ ] Implement legal action masking
- [ ] Train PPO agent with Stable Baselines 3
- [ ] Self-play curriculum
- [ ] Multi-player support beyond 2 players
