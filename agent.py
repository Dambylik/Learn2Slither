import random
import json


def _retuple(obj):
    # json.loads gives lists; the Q-table is keyed by nested tuples.
    if isinstance(obj, list):
        return tuple(_retuple(x) for x in obj)
    return obj


class SnakeAI:
    def __init__(self):
        self.q_table = {}
        self.epsilon = 1.0
        self.lr = 0.1
        self.discount = 0.9
        self.dontlearn = False

    def _key(self, state):
        return state

    def _init_state(self, state):
        key = self._key(state)
        if key not in self.q_table:
            self.q_table[key] = [0.0, 0.0, 0.0, 0.0]

    def choose_action(self, state):
        self._init_state(state)
        if not self.dontlearn and random.random() < self.epsilon:
            return random.randint(0, 3)
        return self.q_table[self._key(state)].index(
            max(self.q_table[self._key(state)])
        )

    def learn(self, state, action, reward, next_state, done):
        if self.dontlearn:
            return
        self._init_state(state)
        self._init_state(next_state)

        key = self._key(state)
        next_key = self._key(next_state)
        current_q = self.q_table[key][action]
        future_q = 0.0 if done else max(self.q_table[next_key])
        new_q = current_q + self.lr * (
            reward + self.discount * future_q - current_q
        )
        self.q_table[key][action] = new_q

    def decay_epsilon(self):
        self.epsilon = max(0.01, self.epsilon * 0.995)

    def save(self, path):
        # State keys are nested tuples; json.dumps round-trips them exactly.
        serialisable = {json.dumps(k): v for k, v in self.q_table.items()}
        with open(path, "w") as f:
            json.dump({"q_table": serialisable, "epsilon": self.epsilon}, f)

    def load(self, path):
        with open(path, "r") as f:
            data = json.load(f)
        self.q_table = {
            _retuple(json.loads(k)): v
            for k, v in data["q_table"].items()
        }
        self.epsilon = data.get("epsilon", 0.01)
