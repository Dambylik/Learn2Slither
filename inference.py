# 1. Force 100% Exploitation (Disable randomness)
agent.epsilon = 0.0

test_episodes = 5
test_scores = []

# Outer Loop: Play 5 test games
for episode in range(test_episodes):
    state = env.reset()
    done = False
    score = 0
    
    # Inner Loop: Play until death
    while not done:
        # Agent picks the best known action (no random moves)
        action = agent.choose_action(state)
        
        # Environment reacts
        next_state, reward, done = env.step(action)
        
        score += reward
        state = next_state
        
        # Notice: agent.learn() is completely gone.
        
    test_scores.append(score)
    
    # Print the result of each game to the console
    print(f"Test Game {episode + 1}: Final Score = {score}")