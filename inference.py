"""
Run a trained model in exploitation-only mode (no learning).
Usage: python inference.py -load <model_path> [-sessions N]
"""
import argparse

from environment import Environment
from snakeAI import SnakeAI


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-load", required=True, help="Path to model file")
    p.add_argument("-sessions", type=int, default=5,
                   help="Number of test games to play")
    args = p.parse_args()

    env = Environment()
    agent = SnakeAI()
    agent.load(args.load)
    agent.dontlearn = True
    agent.epsilon = 0.0

    for episode in range(1, args.sessions + 1):
        state = env.reset()
        done = False
        score = 0
        steps = 0
        max_length = len(env.snake)

        while not done:
            action = agent.choose_action(state)
            state, reward, done = env.step(action)
            score += reward
            steps += 1
            if len(env.snake) > max_length:
                max_length = len(env.snake)

        print(
            f"Game {episode}: score={score} | "
            f"max length={max_length} | steps={steps}"
        )


if __name__ == "__main__":
    main()
