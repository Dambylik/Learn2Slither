REWARDS = {
    "green": 10,
    "red": -10,
    "death": -100,
    "none": -1,
}


class Interpreter:
    def get_full_rays(self, env):
        if not env.snake:
            return (('H', 'W'), ('H', 'W'), ('H', 'W'), ('H', 'W'))

        ray_dirs = [(0, -1), (-1, 0), (0, 1), (1, 0)]
        vision = []
        head_x, head_y = env.snake[0]

        for dir_x, dir_y in ray_dirs:
            ray = ['H']
            curr_x = head_x + dir_x
            curr_y = head_y + dir_y

            while True:
                if (curr_x < 0 or curr_x >= env.width or
                        curr_y < 0 or curr_y >= env.height):
                    ray.append('W')
                    break

                pos = (curr_x, curr_y)
                if pos in env.snake:
                    ray.append('S')
                elif pos in env.green_apples:
                    ray.append('G')
                elif pos == env.red_apple:
                    ray.append('R')
                else:
                    ray.append('0')

                curr_x += dir_x
                curr_y += dir_y

            vision.append(tuple(ray))

        return tuple(vision)

    def get_state(self, env):
        if not env.snake:
            return (('W', 'W'), ('W', 'W'), ('W', 'W'), ('W', 'W'))

        ray_dirs = [(0, -1), (-1, 0), (0, 1), (1, 0)]
        vision = []
        head_x, head_y = env.snake[0]

        for dir_x, dir_y in ray_dirs:
            immediate = None
            ahead = None
            curr_x = head_x + dir_x
            curr_y = head_y + dir_y
            first = True

            while True:
                if (curr_x < 0 or curr_x >= env.width or
                        curr_y < 0 or curr_y >= env.height):
                    cell = 'W'
                else:
                    pos = (curr_x, curr_y)
                    if pos in env.snake:
                        cell = 'S'
                    elif pos in env.green_apples:
                        cell = 'G'
                    elif pos == env.red_apple:
                        cell = 'R'
                    else:
                        cell = '0'

                if first:
                    immediate = cell
                    first = False

                if cell != '0' and ahead is None:
                    ahead = cell

                if (curr_x < 0 or curr_x >= env.width or
                        curr_y < 0 or curr_y >= env.height):
                    break

                curr_x += dir_x
                curr_y += dir_y

            if ahead is None:
                ahead = immediate

            vision.append((immediate, ahead))

        return tuple(vision)

    def get_reward(self, event):
        return REWARDS[event]
