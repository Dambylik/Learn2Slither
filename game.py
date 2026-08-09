import argparse
import sys

from environment import Environment
from interpreter import Interpreter
from agent import SnakeAI

CELL = 50          # pixels per cell
FPS_NORMAL = 10    # human-readable speed

COLORS = {
    "bg":     (30, 30, 30),
    "grid":   (50, 50, 50),
    "snake":  (50, 100, 255),
    "head":   (100, 150, 255),
    "green":  (100, 255, 100),
    "red":    (220, 50, 50),
    "text":   (220, 220, 220),
}

ACTION_NAMES = ["UP", "LEFT", "DOWN", "RIGHT"]


def parse_args():
    p = argparse.ArgumentParser(prog="snake")
    p.add_argument("-size", type=int, default=10,
                   help="Board size (NxN)")
    p.add_argument("-sessions", type=int, default=100,
                   help="Number of training sessions (games)")
    p.add_argument("-save", type=str, default=None,
                   help="Path to export the model after training")
    p.add_argument("-load", type=str, default=None,
                   help="Path to import a previously saved model")
    p.add_argument("-visual", choices=["on", "off"], default="on",
                   help="Graphical window on or off")
    p.add_argument("-dontlearn", action="store_true",
                   help="Exploitation only — do not update Q-table")
    p.add_argument("-step-by-step", dest="step_by_step", action="store_true",
                   help="Pause between agent moves (press any key to advance)")
    p.add_argument("-lr", type=float, default=0.1,
                   help="Learning rate (default 0.1)")
    p.add_argument("-discount", type=float, default=0.9,
                   help="Discount factor gamma (default 0.9)")
    p.add_argument("-strategy", choices=["standard", "greedy"], default="standard",
                   help="Q-update strategy: standard (Bellman) or greedy (no discount)")
    return p.parse_args()


def draw_board(screen, env):
    import pygame
    screen.fill(COLORS["bg"])
    w, h = env.width, env.height

    # Grid lines
    for x in range(w + 1):
        pygame.draw.line(screen, COLORS["grid"],
                         (x * CELL, 0), (x * CELL, h * CELL))
    for y in range(h + 1):
        pygame.draw.line(screen, COLORS["grid"],
                         (0, y * CELL), (w * CELL, y * CELL))

    # Green apples
    for (ax, ay) in env.green_apples:
        pygame.draw.rect(screen, COLORS["green"],
                         (ax * CELL + 4, ay * CELL + 4, CELL - 8, CELL - 8))

    # Red apple
    if env.red_apple:
        rx, ry = env.red_apple
        pygame.draw.rect(screen, COLORS["red"],
                         (rx * CELL + 4, ry * CELL + 4, CELL - 8, CELL - 8))

    # Snake body
    for (sx, sy) in env.snake[1:]:
        pygame.draw.rect(screen, COLORS["snake"],
                         (sx * CELL + 2, sy * CELL + 2, CELL - 4, CELL - 4))

    # Snake head
    if env.snake:
        hx, hy = env.snake[0]
        pygame.draw.rect(screen, COLORS["head"],
                         (hx * CELL + 2, hy * CELL + 2, CELL - 4, CELL - 4))

    pygame.display.flip()


def print_vision(rays):
    up, left, down, right = rays
    up_col = list(reversed(up))
    down_col = list(down)
    left_row = list(reversed(left))
    right_row = list(right)

    h_pad = " " * ((len(left_row) - 1) * 2)

    lines = []
    for ch in up_col[:-1]:
        lines.append(h_pad + ch)
    left_part = " ".join(left_row[:-1])
    right_part = " ".join(right_row[1:])
    lines.append(left_part + " H " + right_part)
    for ch in down_col[1:]:
        lines.append(h_pad + ch)

    print("\n".join(lines))
    print()


def run(args):
    visual = args.visual == "on"

    if visual:
        import pygame
        pygame.init()
        env_tmp = Environment(args.size)
        screen = pygame.display.set_mode(
            (env_tmp.width * CELL, env_tmp.height * CELL)
        )
        pygame.display.set_caption("Learn2Slither")
        clock = pygame.time.Clock()
    else:
        pygame = None
        screen = clock = None

    env = Environment(args.size)
    interpreter = Interpreter()
    agent = SnakeAI(lr=args.lr, discount=args.discount, strategy=args.strategy)

    if args.load:
        agent.load(args.load)
        print(f"Load trained model from {args.load}")

    if args.dontlearn:
        agent.dontlearn = True
        agent.epsilon = 0.0

    for session in range(1, args.sessions + 1):
        env.reset()
        state = interpreter.get_state(env)
        done = False
        max_length = len(env.snake)
        steps = 0
        starving = 0

        while not done:
            if visual:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

            action = agent.choose_action(state)

            if visual:
                print_vision(interpreter.get_full_rays(env))
                print("Action:", ACTION_NAMES[action])
                q = agent.q_table.get(state, [0.0, 0.0, 0.0, 0.0])
                print(f"Q-values: UP={q[0]:.2f} LEFT={q[1]:.2f} "
                      f"DOWN={q[2]:.2f} RIGHT={q[3]:.2f}")

            event = env.step(action)
            done = env.done
            reward = interpreter.get_reward(event)
            next_state = interpreter.get_state(env) if not done else state
            agent.learn(state, action, reward, next_state, done)

            if visual:
                print("Reward:", reward)

            state = next_state
            steps += 1
            length = len(env.snake)
            if length > max_length:
                max_length = length

            starving = 0 if event == "green" else starving + 1
            if starving >= 200:
                done = True

            if visual:
                draw_board(screen, env)
                if args.step_by_step:
                    waiting = True
                    while waiting:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            if event.type == pygame.KEYDOWN:
                                waiting = False
                else:
                    clock.tick(FPS_NORMAL)

        if not args.dontlearn:
            agent.decay_epsilon()

        print(
            f"Game over, max length = {max_length}, "
            f"max duration = {steps}"
        )

    if args.save:
        agent.save(args.save)
        print(f"Save learning state in {args.save}")

    if visual:
        pygame.quit()


if __name__ == "__main__":
    run(parse_args())
