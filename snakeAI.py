import random

class SnakeAI:
    def __init__(self):
        self.q_table = {}
        self.epsilon = 1.0 # 100% exploration at the beginning
        self.lr = 0.1
        self.discount = 0.9 # Discount Factor


    def choose_action(self, state):
        if state not in self.q_table:
            self.q_table[state] = [0.0, 0.0, 0.0, 0.0]
        
        #Exploration vs. Exploitation
        if random.random() < self.epsilon:
            # EXPLORE: Pick a random integer from 0 to 3
            return random.randint(0, 3)
        else:
            # EXPLOIT: Pick the best action known for this state
            q_values = self.q_table[state]
            # Find the highest number in the list, and return its index (0, 1, 2, or 3)
            return q_values.index(max(q_values))

        
        def learn(self, state, action, reward, next_state, done):
            """
            Updates the Q-table based on the action's result.
            """
            if next_state not in self.q_table:
                self.q_table[next_state] = [0.0, 0.0, 0.0, 0.0]
            
            # Extract current knowledge
            current_q = self.q_table[state][action]
            # Calculate Future Potential
            if done:
                # If the game is over, there is no future.
                future_potential_q = 0.0
            else:
                future_potential_q = max(self.q_table[next_state])
            
            # The Bellman Equation (Update Rule)
            # New Q = Old Q + LearningRate * (Reward + (Discount * MaxFuture) - Old Q)
            new_q = current_q + self.lr * (reward + (self.discount * future_potential_q) - current_q)
