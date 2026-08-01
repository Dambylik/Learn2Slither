"""
Evaluate training progression by comparing early vs late session scores.
Usage: python evaluate.py -load <model_path> [-sessions N]
"""
import argparse

from environment import Environment
from snakeAI import SnakeAI


def run_sessions(env, agent, n):
    scores = []
    for _ in range(n):
        state = env.reset()
        done = False
        score = 0
        while not done:
            action = agent.choose_action(state)
            state, reward, done = env.step(action)
            score += reward
        scores.append(score)
    return scores


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-load", required=True, help="Path to model file")
    p.add_argument("-sessions", type=int, default=1000,
                   help="Total sessions to evaluate")
    args = p.parse_args()

    env = Environment()
    agent = SnakeAI()
    agent.load(args.load)
    agent.dontlearn = True
    agent.epsilon = 0.0

    n = args.sessions
    scores = run_sessions(env, agent, n)

    half = max(1, n // 2)
    early_avg = sum(scores[:half]) / half
    late_avg = sum(scores[half:]) / max(1, len(scores[half:]))

    print(f"Sessions run   : {n}")
    print(f"Early avg score: {early_avg:.2f}")
    print(f"Late  avg score: {late_avg:.2f}")


if __name__ == "__main__":
    main()
