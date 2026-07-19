# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Status

No implementation exists yet — only `en.subject.pdf` (the 42 "Learn2Slither" project spec). This file captures the hard requirements from that spec so future work stays inside the graded constraints.

## What this is

A snake that learns to play via **reinforcement learning (Q-learning only)**. Board is 10x10. Snake starts length 3. Two green apples (grow +1), one red apple (shrink -1). Game over on wall hit, self-collision, or length 0. Goal: reach length ≥10 and survive long.

## Hard constraints (violating these = score 0 or heavy penalty)

- **Q-learning only** — Q-table or neural network. No other model allowed (score 0 otherwise).
- **Snake vision only** — the agent sees ONLY the 4 lines (up/left/down/right) extending from the head. Feeding any other board info to the agent = **-42 penalty**. State must be derived solely from these 4 rays; actions decided solely from state.
- **Vision encoding**: `W`=wall, `H`=head, `S`=body, `G`=green apple, `R`=red apple, `0`=empty.
- **4 actions**: UP, LEFT, DOWN, RIGHT.
- Program must not crash unexpectedly (non-functional → 0).
- Python: must pass `flake8` (the required norm; `alias norminette_python=flake8`).

## Required CLI / behavior

The main entry point (spec calls it `snake`) must support these flags:

- `-sessions N` — number of training sessions (games).
- `-save <path>` — export model (Q-values) to one file.
- `-load <path>` — import a model to restore learning state.
- `-visual on|off` — graphical board window; `off` for fast training.
- `-dontlearn` — exploitation only: ignore rewards, do not update Q. Used to evaluate a model without altering it.
- `-step-by-step` — pause between agent moves.
- Display speed configurable, with at least one human-readable speed.

Board is shown in a **graphical window**; the vision state and chosen action are printed to the **terminal**. Each session ends printing `max length` and `max duration`.

## Required deliverables

- A `models/` folder with **at least 3 trained model files**: 1, 10, and 100 sessions (showing learning progression). More/longer models encouraged.
- Models must load and run with `-dontlearn` to verify performance.

## Intended module structure

Spec (Part 6) requires a **modular** design so each part is separately evaluable. Keep these concerns in separate modules:

- **Environment/Board** — board state, apples, snake movement, collision/game-over, reward emission.
- **State/Vision** — extracts the 4-directional view from the head; enforces the "vision only" constraint.
- **Agent** — Q-function (table or NN), action selection with exploration-vs-exploitation, Q updates, model export/import, `dontlearn` switch.
- **Display/CLI** — graphical board, terminal vision/action output, arg parsing.

## Commands

Nothing to build/run yet. Once Python code exists:

```
flake8 .          # lint (required norm)
```

Grading clones into a fresh empty dir with a venv — keep dependencies declared (e.g. `requirements.txt`) and the project runnable from a clean clone.
