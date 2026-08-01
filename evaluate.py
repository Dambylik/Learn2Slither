# 1. Slice the history into early and late phases
early_games = rewards_history[:500]
late_games = rewards_history[-500:]

# 2. Calculate the averages
early_avg = sum(early_games) / len(early_games)
late_avg = sum(late_games) / len(late_games)

# 3. Print the results using f-strings
print(f"Average of first 500 games (Exploration): {early_avg}")
print(f"Average of last 500 games (Exploitation): {late_avg}")