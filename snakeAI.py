import random
import json


class SnakeAI:
    def __init__(self):
        self.q_table = {}
        self.epsilon = 1.0
        self.lr = 0.1
        self.discount = 0.9
        self.dontlearn = False

    def _init_state(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0, 0.0]

    def choose_action(self, state):
        self._init_state(state)
        if not self.dontlearn and random.random() < self.epsilon:
            return random.randint(0, 3)
        q_values = self.q_table[state]
        return q_values.index(max(q_values))

    def learn(self, state, action, reward, next_state, done):
        if self.dontlearn:
            return
        self._init_state(state)
        self._init_state(next_state)

        current_q = self.q_table[state][action]
        future_q = 0.0 if done else max(self.q_table[next_state])
        new_q = current_q + self.lr * (
            reward + self.discount * future_q - current_q
        )
        self.q_table[state][action] = new_q

    def decay_epsilon(self):
        self.epsilon = max(0.01, self.epsilon * 0.995)

    def save(self, path):
        # Convert tuple keys to strings for JSON serialisation
        serialisable = {str(k): v for k, v in self.q_table.items()}
        with open(path, "w") as f:
            json.dump({"q_table": serialisable, "epsilon": self.epsilon}, f)

    def load(self, path):
        with open(path, "r") as f:
            data = json.load(f)
        # Convert string keys back to tuples
        self.q_table = {
            tuple(k.strip("()").replace("'", "").split(", ")): v
            for k, v in data["q_table"].items()
        }
        self.epsilon = data.get("epsilon", 0.01)
