

env = Environment()
agent = SnakeAI()

games = 10000
rewards_history = []

# Outer Loop: Play 10,000 games
for game in range(games):
    
    # Start a fresh game and get the first vision
    state = env.reset()
    done = False
    current_score = 0
    
    # Inner Loop: Markov Decision Process
    while not done:
        
        # Ask the agent to pick an action based on the current 'state'
        action = agent.choose_action(state)
        
        # Pass that action to the environment to get the results
        next_state, reward, done = env.step(action)

        #Accumulate Points (Immediately after getting the reward)
        current_score += reward
        
        # Pass the results back to the agent so it can update its Q-table
        agent.learn(state, action, reward, next_state, done)
        
        # Shift the state forward for the next frame
        state = next_state

        rewards_history.append(current_score)
        
    # After the game ends, decay epsilon
    agent.epsilon = max(0.01, agent.epsilon * 0.99)