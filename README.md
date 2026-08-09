# Learn2Slither

A Snake that teaches **itself** to play using **Q-learning** — a form of
reinforcement learning. Nobody tells the snake the rules; it discovers them by
playing thousands of games and remembering what worked.

---

## Table of contents

1. [Quick start](#quick-start) — get it running in 3 commands
2. [Concepts: a 5-minute RL primer](#concepts-a-5-minute-rl-primer)
3. [How the pieces fit together](#how-the-pieces-fit-together) — the big picture
4. [The snake's eyes: vision & state](#the-snakes-eyes-vision--state)
5. [Rewards: how the snake knows good from bad](#rewards)
6. [Q-learning: the learning rule](#q-learning-the-learning-rule)
7. [Running it, step by step](#running-it-step-by-step)
8. [The models & learning progression](#the-models--learning-progression)
9. [Strategy comparison](#strategy-comparison)
10. [Project structure](#project-structure)

---

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate       # 1. make a sandbox
pip install -r requirements.txt                          # 2. install pygame
python3 game.py -load models/5000sess.json -dontlearn    # 3. watch a trained snake play
```

That third command opens a window and plays a fully-trained snake that reaches
length 10+ every game. Read on to understand *how* it got that good.

---

## Concepts: a 5-minute RL primer

Reinforcement learning is **learning by trial and error**. There is no teacher
handing out correct answers — only an environment that hands out **rewards**.

Five words carry the whole idea. Meet them once here; they reappear everywhere.

| Word | Plain meaning | In our snake |
|------|---------------|--------------|
| **Agent** | The thing that makes decisions | The snake's "brain" |
| **Environment** | The world it acts in | The 10×10 board |
| **State** | What the agent can see *right now* | The 4 rays from the snake's head |
| **Action** | A choice it can make | UP / LEFT / DOWN / RIGHT |
| **Reward** | A number: good (+) or bad (−) | +10 eat green, −100 die, … |

The agent lives in a loop. Forever:

```
        ┌──────────────────────────────────────────────┐
        │                                                │
        ▼                                                │
   ┌─────────┐   sees    ┌────────┐   picks   ┌────────┐ │
   │  STATE  │──────────▶│ AGENT  │──────────▶│ ACTION │ │
   └─────────┘           └────────┘           └────────┘ │
                                                   │      │
                                                   ▼      │
                                            ┌─────────────┴──┐
                                            │  ENVIRONMENT   │
                                            │  moves snake,  │
                                            │  gives REWARD  │
                                            └────────────────┘
                                                   │
                              new state + reward ──┘
```

Over many loops, the agent nudges its behaviour so that **future rewards get
bigger**. That nudging is the "learning" — and the specific rule we use is
called **Q-learning** (explained [below](#q-learning-the-learning-rule)).

> **Why is this hard?** *Delayed reward.* The move that lets you eat an apple 5
> steps from now looks identical to a useless move *right now* — the +10 only
> arrives later. Q-learning's whole job is to trace that future reward back to
> the move that earned it.

---

## How the pieces fit together

The code mirrors the five concepts almost one-to-one. Four modules, each doing
one job (the subject requires this separation so each part can be graded alone):

```
   ┌───────────────────────────────────────────────────────────────┐
   │                          game.py                                │
   │        CLI · session loop · window · terminal output            │
   │                    (the referee & scoreboard)                   │
   └───────┬───────────────────┬───────────────────┬────────────────┘
           │                   │                   │
           ▼                   ▼                   ▼
   ┌───────────────┐   ┌───────────────┐   ┌───────────────┐
   │ environment.py│   │ interpreter.py│   │   agent.py    │
   │               │   │               │   │               │
   │  the BOARD    │   │ eyes + rewards│   │  the BRAIN    │
   │ snake, apples │   │ rays → STATE  │   │  Q-table,     │
   │ collisions    │   │ event→ REWARD │   │  learning     │
   └───────────────┘   └───────────────┘   └───────────────┘
```

One full turn of the game, following the data:

```
 1. interpreter reads the board  ──▶  STATE  (4 rays)
 2. agent looks up STATE in its Q-table  ──▶  ACTION
 3. environment moves the snake by ACTION  ──▶  EVENT (green/red/none/death)
 4. interpreter turns EVENT into a  ──▶  REWARD number
 5. agent updates its Q-table using (state, action, reward, next state)
 6. repeat until the snake dies
```

Notice step 2: the agent **only ever sees the state** — never the real board,
never coordinates, never the snake's length. That's a hard rule of the project
(feeding it more = a penalty). It learns to play half-blind.

---

## The snake's eyes: vision & state

The snake is **not** allowed to see the whole board. It sees only **4 rays**
shooting out from its head — up, left, down, right — like headlights in a dark
corridor.

```
                       W                      Legend
                       0                      ───────
                       0                      W = wall
                       G   ← green apple      H = head
                       0     up this ray!     S = body segment
     W  0  0  0  0  0  H  S  S  0  0  W        G = green apple
                       0                      R = red apple
                       0                      0 = empty
                       R   ← red apple        (a  ·  = the snake cannot
                       0     down this ray       see it — it's off the rays!)
                       W
```

Everything **off** the four lines is invisible. An apple one cell diagonally
away might as well not exist. The snake has to succeed anyway — that's the
challenge.

### Turning eyes into a "state"

A raw ray like `H S S 0 0 W` is too detailed — there'd be millions of possible
views and the snake could never learn them all. So `interpreter.py` compresses
each ray to just **two facts**:

```
   per ray:  ( immediate ,  ahead )
                  │            │
                  │            └── the first non-empty thing further down the ray
                  └── what's in the very next cell (used to detect danger)
```

The full state is those two facts for all four directions:

```
   STATE = ( (up_immediate,  up_ahead),
             (left_immediate, left_ahead),
             (down_immediate, down_ahead),
             (right_immediate, right_ahead) )

   example:  (('0','G'), ('W','W'), ('S','S'), ('0','0'))
              └─ up: next cell empty, a green apple is up there
                        └─ left: wall right next to me — don't go left!
```

This single tuple is the **only** thing the brain gets to make its decision.

---

## Rewards

After every move, the environment reports what happened, and `interpreter.py`
turns it into a number. Bigger number = "do that again"; negative = "avoid".

| Event | Reward | Why this number |
|-------|-------:|-----------------|
| 🟢 ate a green apple | **+10** | The goal — grow. Big carrot. |
| 🔴 ate a red apple | **−10** | Shrinks the snake — bad. |
| ⬛ moved into empty space | **−1** | Small cost per step, so *dawdling* hurts a little. Pushes the snake to *find* food instead of looping forever. |
| 💀 died (wall / self / length 0) | **−100** | The catastrophe. Huge stick. |

> **The subtle one is the −1.** If an empty step cost *nothing* (0), a
> "clever" snake could survive forever by driving in safe circles and never
> risk going for food — technically alive, never growing. The small penalty
> makes standing still slightly worse than progress, so hunting apples wins.

---

## Q-learning: the learning rule

The brain keeps one big lookup table — the **Q-table**. For every state it has
ever seen, it stores four numbers: "how good is UP / LEFT / DOWN / RIGHT from
here?" Those numbers are **Q-values** (Q = "quality").

```
   Q-table  (a dictionary)
   ┌─────────────────────────────┬──────────────────────────────┐
   │ STATE (the key)             │  Q-values  [UP, LEFT, DOWN, R]│
   ├─────────────────────────────┼──────────────────────────────┤
   │ (('0','G'),('W','W'),…)     │  [ 8.4, -3.1,  0.2,  1.7 ]    │  ← UP is best here
   │ (('S','S'),('0','0'),…)     │  [-5.0,  2.3,  4.9, -1.2 ]    │  ← DOWN is best here
   │ …                           │  …                            │
   └─────────────────────────────┴──────────────────────────────┘
```

### Choosing a move: explore vs. exploit

If the snake *always* picked its current best guess, it would never discover
better moves. So it flips a weighted coin — **ε-greedy**:

```
        roll a random number
                 │
        ┌────────┴─────────┐
   < ε (explore)      ≥ ε (exploit)
        │                  │
        ▼                  ▼
   pick a RANDOM      pick the action with the
   action            HIGHEST Q-value for this state
```

`ε` (epsilon) starts at **1.0** (100 % random — pure flailing) and multiplies
by **0.995** after each game, down to a floor of **0.01**. So early on the
snake explores wildly; later it mostly trusts what it learned.

### The update: the Bellman equation

After each move the snake nudges the Q-value of the action it just took, using
the reward it got plus the *best* it thinks it can do from the next state:

```
   Q(s,a) ←  Q(s,a)  +  α · [  r  +  γ · max Q(s',·)  −  Q(s,a) ]
   ───────   ──────       ─    ─      ─   ────────────   ──────
   new       old       rate  reward disc.  best value    old
   estimate  estimate  (0.1)        (0.9)  from NEXT     estimate
                                            state

   In words: "Nudge my old guess toward
             (what I just got) + (0.9 × the best I can do next)."
```

- **α = 0.1** (learning rate) — how big each nudge is. Small = slow but stable.
- **γ = 0.9** (discount) — how much the *future* matters. High = far-sighted.
- `max Q(s',·)` — this is what makes it look ahead: it credits the current move
  with the value of the *best* move available afterwards.

Run this update a few hundred thousand times and the table fills in with a
genuinely good policy — no human ever told it "walls are bad".

---

## Running it, step by step

### Step 0 — one-time setup

```bash
python3 -m venv .venv          # create an isolated Python environment
source .venv/bin/activate      # activate it (Windows: .venv\Scripts\activate)
pip install -r requirements.txt   # installs pygame (for the window)
```

### Step 1 — watch a trained snake (the fun part)

```bash
python3 game.py -load models/5000sess.json -dontlearn
```

- `-load …` loads a brain that already trained for 5000 games.
- `-dontlearn` = **exploitation only**: freeze the table, take the best move
  every time, don't learn (so you measure the model honestly).
- A window opens; the **terminal** prints, each move, the vision + chosen action
  + Q-values + reward. Each game ends with `Game over, max length = …`.

### Step 2 — watch it think, one move at a time

```bash
python3 game.py -load models/5000sess.json -dontlearn -step-by-step
```

`-step-by-step` **pauses after every move** — press any key (with the window
focused) to advance. Great for reading the vision printout and seeing *why* it
chose each action.

### Step 3 — train your own snake from scratch

```bash
python3 game.py -sessions 1000 -visual off -save models/mine.json
```

- `-sessions 1000` — play 1000 games, learning the whole time.
- `-visual off` — **no window, no printing → trains far faster.** Use this for
  training; only turn visuals on to watch.
- `-save …` — write the learned Q-table to a file when done.

Watch the `max length` numbers scroll by — they should trend upward as it
learns.

### Step 4 — compare a beginner to an expert

```bash
python3 game.py -load models/1sess.json    -dontlearn -sessions 5   # near-random flailing
python3 game.py -load models/5000sess.json -dontlearn -sessions 5   # confident, length 10+
```

Same snake, different amounts of practice. This side-by-side *is* the proof
that it learned.

### All the flags

| Flag | Default | What it does |
|------|---------|--------------|
| `-sessions N` | 100 | How many games to play |
| `-visual on\|off` | on | Show the window (`off` = fast, silent training) |
| `-save <path>` | — | Save the learned brain to a file afterwards |
| `-load <path>` | — | Load a brain from a file first |
| `-dontlearn` | off | Freeze learning: just play, don't update (for testing a model) |
| `-step-by-step` | off | Pause after each move; press a key to continue |
| `-size N` | 10 | Board size (bonus: models play on any size) |

---

## The models & learning progression

`models/` contains five brains trained for increasing numbers of games. The
subject requires at least 1, 10 and 100 sessions; the snake needs *far* more to
play well, so 1000 and 5000 are included too.

Measured over 30 evaluation games each (`-dontlearn`):

```
   avg final length
   30 ┤                                            ●  5000 sessions (≈26, ≥10 every game)
   25 ┤                                           /
   20 ┤                                          /
   15 ┤                                         /
   10 ┤·············· target ·················/···········
    5 ┤   ●─────────●──────────────●─────────/
    0 ┤   1        10            100       1000
       └────────────────────────────────────────────────▶  training sessions (log-ish)
          3.3      3.1          3.5        7.0
```

The jump from 1000 → 5000 is where it crosses the length-10 goal reliably. The
early models (1, 10, 100) barely beat random — that's expected, and it's the
*progression* that demonstrates learning.

Regenerate them all with:

```bash
python3 game.py -sessions 1    -visual off -save models/1sess.json
python3 game.py -sessions 10   -visual off -save models/10sess.json
python3 game.py -sessions 100  -visual off -save models/100sess.json
python3 game.py -sessions 1000 -visual off -save models/1000sess.json
python3 game.py -sessions 5000 -visual off -save models/5000sess.json
```

Each file is plain JSON: the whole Q-table (state → 4 values) plus the current
epsilon.

> **Anti-loop cap:** a snake that circles without eating is stopped after 200
> "starving" steps (the counter resets every time it eats a green apple). So a
> well-fed snake plays indefinitely, but a stuck one ends — no infinite games.

---

## Strategy comparison

To measure the effect of different update strategies and hyperparameters, five
models were trained for 1000 sessions each and evaluated over 20 games with
`-dontlearn` (no learning, pure exploitation).

What we are measuring:
- **avg length** — how long the snake grows on average; the main quality metric
- **max length** — the best single game; shows the ceiling of what the strategy learned
- **avg duration** — average steps per game; high duration with low length means the snake survives but avoids food (looping)

### How they were trained

```bash
python3 game.py -sessions 1000 -visual off -strategy standard -lr 0.1 -discount 0.9 -save models/1000sess_standard_baseline.json
python3 game.py -sessions 1000 -visual off -strategy standard -lr 0.5 -discount 0.9 -save models/1000sess_standard_lr05.json
python3 game.py -sessions 1000 -visual off -strategy standard -lr 0.1 -discount 0.3 -save models/1000sess_standard_disc03.json
python3 game.py -sessions 1000 -visual off -strategy greedy   -lr 0.1              -save models/1000sess_greedy_lr01.json
python3 game.py -sessions 1000 -visual off -strategy greedy   -lr 0.5              -save models/1000sess_greedy_lr05.json
```

### How they were evaluated

```bash
python3 game.py -load models/1000sess_standard_baseline.json -dontlearn -sessions 20 -visual off
python3 game.py -load models/1000sess_standard_lr05.json     -dontlearn -sessions 20 -visual off
python3 game.py -load models/1000sess_standard_disc03.json   -dontlearn -sessions 20 -visual off
python3 game.py -load models/1000sess_greedy_lr01.json       -dontlearn -sessions 20 -visual off
python3 game.py -load models/1000sess_greedy_lr05.json       -dontlearn -sessions 20 -visual off
```

### Results

| Model | Strategy | lr | discount | Avg length | Max length | Avg duration |
|-------|----------|----|----------|:----------:|:----------:|:------------:|
| standard_baseline | standard | 0.1 | 0.9 | 7.1 | 13 | 102 |
| standard_lr05 | standard | 0.5 | 0.9 | 6.9 | 14 | 47 |
| standard_disc03 | standard | 0.1 | 0.3 | 6.4 | 14 | 103 |
| **greedy_lr01** | greedy | 0.1 | — | **8.7** | **16** | 76 |
| greedy_lr05 | greedy | 0.5 | — | 5.9 | 11 | 77 |

### Key takeaways

- **greedy_lr01 wins** on avg and max length — the snake learns well even without discounting future rewards
- **greedy_lr05** performs worst — a high learning rate with greedy strategy causes Q-values to overshoot and become unstable
- **standard_baseline** is the most consistent — high avg duration means it survives longer per game
- **higher lr (0.5)** hurts in both strategies — Q-values overshoot
- **low discount (0.3)** slightly hurts vs baseline — being shortsighted costs a little

---

## Project structure

```
.
├── game.py          # entry point: CLI, session loop, pygame window, output (referee)
├── environment.py   # board, snake movement, apples, collisions          (the world)
├── interpreter.py   # 4 rays → state, and event → reward                 (eyes + judge)
├── agent.py         # Q-table, ε-greedy choice, Bellman update, save/load (the brain)
├── models/          # 1 / 10 / 100 / 1000 / 5000-session trained brains
└── requirements.txt
```

These modules map directly onto the concepts: **environment** = the world,
**interpreter** = state + reward, **agent** = the learner, **game** = the loop
that ties them together and shows it to you.

## Linting

The project follows the required norm (flake8):

```bash
flake8 .
```
