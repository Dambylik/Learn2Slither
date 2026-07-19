# Learn2Slither — Learning Plan

A step-by-step plan for approaching the reinforcement-learning snake project.
Each step lists **what to build** and **what you must be able to explain/prove**
(evaluation checkpoints — the things a peer evaluator will probe).

---

## Step 0 — RL foundations (before touching code)

**Learn:** What an MDP is — states, actions, rewards, transitions. The
agent-environment loop. Why "learn by trial and error" ≠ supervised learning
(no labels, only rewards). What "policy" means.

**Checkpoint — you can answer:**
- What is a state vs. an observation? (Matters here: your snake gets a *partial* observation, not the full board.)
- Why does delayed reward make this hard? (Eating an apple 5 moves from now — how does the agent credit the move it made now?)

---

## Step 1 — Environment / Board

**Build:** 10×10 grid. Snake length 3, placed randomly and contiguous. 2 green
apples, 1 red apple, random cells. Movement, wall collision, self-collision,
length-0 → game over. Green = +1 length + respawn green; red = −1 length +
respawn red.

**Learn:** How to represent the environment as a clean
`step(action) → (new_state, reward, done)` interface. This is the standard RL
environment contract (same shape as OpenAI Gym).

**Checkpoint:**
- Can you run the env with random actions and never crash? (No apple spawning on the snake, no two apples same cell.)
- Is board logic 100% separate from the agent? (Part 6 requires modularity — evaluators test parts independently.)

---

## Step 2 — State / Vision (the trap step)

**Build:** From the head, cast 4 rays (up/left/down/right). Encode each cell as
`W H S G R 0`. This — and *only* this — is what the agent receives.

**Learn:** The difference between the full board and the agent's observation.
Why partial observability changes everything. How to turn 4 rays into a compact
state key the Q-function can index.

**Checkpoint (this is where points get lost):**
- Prove the agent uses *only* the 4 rays. Any extra info = **−42**. Does my state include the snake's absolute position? Its length? Apple coordinates? If yes → penalty.
- What information does the snake genuinely *not* have? (E.g. an apple one cell diagonally is invisible.) Can you explain how the snake still learns despite this?
- How do you keep the state space small enough for a Q-table to fill in? (Encode full ray contents, or just "nearest interesting thing + distance"? This choice decides whether learning converges.)

---

## Step 3 — Action

**Build:** 4 discrete actions UP/LEFT/DOWN/RIGHT. Print state + chosen action to
the terminal each move.

**Checkpoint:**
- Terminal shows vision + action; graphical window shows the board (spec requires this split).
- Does the agent decide *only* from the state object, with no back-channel to the board?

---

## Step 4 — Rewards

**Build:** Reward function: green apple +, red apple −, nothing = small −, game
over = big −.

**Learn:** Reward shaping. Why "nothing = small negative" matters (encourages
the snake to *find* food rather than survive by looping). How reward magnitudes
change behavior.

**Checkpoint:**
- Can you justify each number? (E.g. "why is death −100 and empty-move −1?")
- What happens to behavior if the empty-move penalty is 0? (Snake stalls / loops forever.) You should be able to predict this.

---

## Step 5 — Q-learning (the core, the graded model)

**Learn (the heart of the project):**
- The Q-value: `Q(state, action)` = expected long-term reward.
- The Bellman update — **memorize and understand this**:
  `Q(s,a) ← Q(s,a) + α [ r + γ·max_a' Q(s',a') − Q(s,a) ]`
- What each hyperparameter *does*: **α** (learning rate — how fast you overwrite old estimates), **γ** (discount — how much future matters), **ε** (exploration rate).
- **Exploration vs exploitation**: ε-greedy. Why a snake that always picks "best" never discovers better moves. Why you decay ε over training.

**Build:** Q-table (dict keyed by state → 4 action values). Update after every
step. ε-greedy action selection with decay.

**Checkpoint (must survive defense):**
- Explain every term in the Bellman equation in your own words.
- Why is `max_a' Q(s',a')` used and not the action actually taken next? (Q-learning is *off-policy*.)
- Show a training curve: max length rising over sessions. If it doesn't rise, your state design (Step 2) or rewards (Step 4) are wrong — not the algorithm.
- Why Q-table here and not a neural network? (Small discrete state space → table is simpler and converges. NN is allowed but overkill unless state space explodes.)

---

## Step 6 — Model export / import + `dontlearn`

**Build:** Save the Q-table to one file; load it back. A `-dontlearn` switch
that freezes updates and ignores rewards (pure exploitation, ε=0).

**Learn:** Why you separate *training* from *evaluation*. `-dontlearn` lets you
measure a model honestly without it changing mid-test.

**Checkpoint:**
- Load a model, run with `-dontlearn`, get *reproducible* performance.
- Does the loaded 100-session model visibly beat the 1-session model?

---

## Step 7 — CLI + display modes

**Build:** Flags: `-sessions N`, `-save`, `-load`, `-visual on|off`,
`-dontlearn`, `-step-by-step`. Configurable speed with a human-readable option.
`-visual off` disables display + terminal output for fast training. Print
`max length` and `max duration` per session.

**Checkpoint:**
- Both example command lines from the spec run correctly.
- Training with `-visual off` is *much* faster than with it on.

---

## Step 8 — Train the required models

**Build:** Train and save **at least 3 models: 1, 10, 100 sessions**. Likely
also 1000+ to hit length ≥10.

**Checkpoint (the actual grade):**
- Snake reaches **length ≥ 10** with a well-trained model.
- Clear progression: 1-session snake is near-random; 100-session is competent.
- Each model loads and runs with `-dontlearn`.

---

## Step 9 — Norm + clean-clone check

**Checkpoint:**
- `flake8 .` passes with zero errors.
- Fresh `git clone` into an empty dir + venv runs everything. Models are committed in `models/`.

---

## Suggested build order

Env (1) → Vision (2) → random-action loop to test → Rewards (4) →
Q-learning (5) → CLI/save/load (6,7) → train (8). Build the display last-ish;
train headless.

**The two steps that decide whether it works at all:** Step 2 (state design —
too much info penalized, too little won't learn) and Step 5 (understanding the
Bellman update well enough to debug it). Spend your learning time there.
