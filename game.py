import argparse
import sys
import time

from environment import Environment
from snakeAI import SnakeAI

CELL = 50          # pixels per cell
FPS_NORMAL = 10    # human-readable speed
FPS_FAST = 60

COLORS = {
    "bg":     (30, 30, 30),
    "grid":   (50, 50, 50),
    "snake":  (0, 200, 0),
    "head":   (0, 255, 100),
    "green":  (100, 255, 100),
    "red":    (220, 50, 50),
    "text":   (220, 220, 220),
}

ACTION_NAMES = ["UP", "LEFT", "DOWN", "RIGHT"]


def parse_args():
    p = argparse.ArgumentParser(prog="snake")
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
    return p.parse_args()


def draw_board(screen, env, font):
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


def print_vision(state, action):
    labels = ["UP", "LEFT", "DOWN", "RIGHT"]
    rays = dict(zip(labels, state))
    print("Vision:", rays, "| Action:", ACTION_NAMES[action])


def run(args):
    visual = args.visual == "on"

    if visual:
        import pygame
        pygame.init()
        env_tmp = Environment()
        screen = pygame.display.set_mode(
            (env_tmp.width * CELL, env_tmp.height * CELL)
        )
        pygame.display.set_caption("Learn2Slither")
        font = pygame.font.SysFont(None, 24)
        clock = pygame.time.Clock()
    else:
        pygame = None
        screen = font = clock = None

    env = Environment()
    agent = SnakeAI()

    if args.load:
        agent.load(args.load)
        print(f"Model loaded from {args.load}")

    if args.dontlearn:
        agent.dontlearn = True
        agent.epsilon = 0.0

    for session in range(1, args.sessions + 1):
        state = env.reset()
        done = False
        max_length = len(env.snake)
        steps = 0

        while not done:
            if visual:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()

            action = agent.choose_action(state)

            if visual:
                print_vision(state, action)

            next_state, reward, done = env.step(action)
            agent.learn(state, action, reward, next_state, done)

            state = next_state
            steps += 1
            length = len(env.snake)
            if length > max_length:
                max_length = length

            if visual:
                draw_board(screen, env, font)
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
            f"Session {session}/{args.sessions} | "
            f"max length: {max_length} | max duration: {steps} steps"
        )

    if args.save:
        agent.save(args.save)
        print(f"Model saved to {args.save}")

    if visual:
        pygame.quit()


if __name__ == "__main__":
    run(parse_args())
