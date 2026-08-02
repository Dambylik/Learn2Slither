# Learn2Slither

A Snake game where the agent learns to play using **Q-learning** (reinforcement learning). Part of the 42 school curriculum.

## How it works

- 10×10 board, snake starts at length 3
- 2 green apples (eat → grow +1), 1 red apple (eat → shrink -1)
- Game over on wall hit, self-collision, or length reaching 0
- The agent sees only 4 rays cast from its head (UP, LEFT, DOWN, RIGHT)
- Each ray encodes what's in that direction: `W`=wall, `S`=body, `G`=green apple, `R`=red apple, `0`=empty
- Actions: UP, LEFT, DOWN, RIGHT

## Project structure

```
.
├── game.py          # Entry point, CLI, rendering loop
├── environment.py   # Board, snake movement, apples, rewards, vision
├── snakeAI.py       # Q-table agent, action selection, learning, save/load
├── models/          # Saved model files
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python game.py [options]
```

### Flags

| Flag | Default | Description |
|---|---|---|
| `-sessions N` | 100 | Number of games to run |
| `-visual on\|off` | on | Show graphical window |
| `-save <path>` | — | Save model to file after training |
| `-load <path>` | — | Load a previously saved model |
| `-dontlearn` | — | Exploit only, no Q-table updates |
| `-step-by-step` | — | Pause between each move (press any key) |

### Examples

**Basic training with visual:**
```bash
python game.py -sessions 100
```

**Fast training without window:**
```bash
python game.py -sessions 1000 -visual off
```

**Train and save the model:**
```bash
python game.py -sessions 100 -save models/my_model.json
```

**Load a model and watch it play (no learning):**
```bash
python game.py -load models/my_model.json -dontlearn -sessions 10
```

**Step-by-step mode:**
```bash
python game.py -sessions 5 -step-by-step
```

## Models

The `models/` folder must contain at least 3 trained model files showing learning progression:

```bash
python3 game.py -sessions 1 -visual off -save models/1sess.json
python3 game.py -sessions 10 -visual off -save models/10sess.json
python3 game.py -sessions 100 -visual off -save models/100sess.json
```

Each model file is a JSON containing the full Q-table and epsilon value. You can verify a model without altering it:

```bash
python3 game.py -load models/100sess.json -dontlearn -sessions 10
```

## Evaluating a model

`-dontlearn` is only meaningful when combined with `-load`. It freezes the Q-table so the agent purely exploits what it has learned, without altering the model.

**Workflow:**

1. Train and save:
   ```bash
   python3 game.py -sessions 100 -visual off -save models/100sess.json
   ```
2. Evaluate without altering:
   ```bash
   python3 game.py -load models/100sess.json -dontlearn -sessions 10
   ```

**Metrics to watch** in the terminal output:

| Metric | What it means | Good sign |
|---|---|---|
| `max length` | Longest the snake grew in a session | Closer to 10+ |
| `max duration` | Most steps survived in a session | Higher = better survival |

A well-trained model should show consistent `max length` and `max duration` across sessions. Compare models trained with different session counts to see learning progression:

```bash
python3 game.py -load models/1sess.json -dontlearn -sessions 10
python3 game.py -load models/10sess.json -dontlearn -sessions 10
python3 game.py -load models/100sess.json -dontlearn -sessions 10
```

## Output

- Terminal: prints the snake's vision state and chosen action each step, then a summary per session:
  ```
  Session 42/100 | max length: 7 | max duration: 312 steps
  ```
- Window: live graphical board (green head, green body, green/red apples)

## Linting

```bash
flake8 .
```
