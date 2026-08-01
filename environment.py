import random


class Environment:
    def __init__(self):
        self.width = 10
        self.height = 10
        self.snake = []
        self.green_apples = []
        self.red_apple = None
        self.done = False

    def reset(self):
        self.done = False
        self._place_snake()
        self._place_apples()
        return self._get_state()

    def step(self, action):
        directions = {
            0: (0, -1),   # UP
            1: (-1, 0),   # LEFT
            2: (0, 1),    # DOWN
            3: (1, 0)     # RIGHT
        }
        dir_x, dir_y = directions[action]
        head_x, head_y = self.snake[0]
        new_head = (head_x + dir_x, head_y + dir_y)

        reward = -1

        # Fatal collision: wall or self
        if (new_head[0] < 0 or new_head[0] >= self.width or
                new_head[1] < 0 or new_head[1] >= self.height or
                new_head in self.snake[:-1]):
            self.done = True
            return self._get_state(), -100, self.done

        self.snake.insert(0, new_head)

        if new_head in self.green_apples:
            reward = 10
            self.green_apples.remove(new_head)
            self._spawn_green_apple()
            # tail stays: snake grows by 1
        elif new_head == self.red_apple:
            reward = -10
            self.red_apple = None
            self._spawn_red_apple()
            # normal tail removal + one extra to shrink
            self.snake.pop()
            if self.snake:
                self.snake.pop()
            if not self.snake:
                self.done = True
                return self._get_state(), -100, self.done
        else:
            self.snake.pop()

        return self._get_state(), reward, self.done

    def _get_state(self):
        """
        Cast 4 rays (UP, LEFT, DOWN, RIGHT) from the head.
        Each ray is a string of cell labels: H, W, S, G, R, 0.
        The head cell itself is labeled H; then we walk outward.
        """
        ray_dirs = [(0, -1), (-1, 0), (0, 1), (1, 0)]
        vision = []
        head_x, head_y = self.snake[0]

        for dir_x, dir_y in ray_dirs:
            ray = ""
            curr_x, curr_y = head_x, dir_y + head_y

            # Walk from the cell immediately next to the head outward
            curr_x = head_x + dir_x
            curr_y = head_y + dir_y

            while True:
                # Wall check
                if (curr_x < 0 or curr_x >= self.width or
                        curr_y < 0 or curr_y >= self.height):
                    ray += "W"
                    break

                pos = (curr_x, curr_y)
                if pos in self.snake:
                    ray += "S"
                elif pos in self.green_apples:
                    ray += "G"
                elif pos == self.red_apple:
                    ray += "R"
                else:
                    ray += "0"

                curr_x += dir_x
                curr_y += dir_y

            vision.append(ray)

        return tuple(vision)

    def _place_snake(self):
        while True:
            head_x = random.randint(0, self.width - 1)
            head_y = random.randint(0, self.height - 1)
            direction = random.choice([(0, -1), (-1, 0), (0, 1), (1, 0)])

            mid_x = head_x + direction[0]
            mid_y = head_y + direction[1]
            tail_x = mid_x + direction[0]
            tail_y = mid_y + direction[1]

            if (0 <= tail_x < self.width and 0 <= tail_y < self.height and
                    0 <= mid_x < self.width and 0 <= mid_y < self.height):
                self.snake = [
                    (head_x, head_y),
                    (mid_x, mid_y),
                    (tail_x, tail_y)
                ]
                break

    def _place_apples(self):
        self.green_apples = []
        self.red_apple = None
        empty = self._empty_cells()
        chosen = random.sample(empty, 3)
        self.green_apples = [chosen[0], chosen[1]]
        self.red_apple = chosen[2]

    def _empty_cells(self):
        return [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in self.snake
            and (x, y) not in self.green_apples
            and (x, y) != self.red_apple
        ]

    def _spawn_green_apple(self):
        empty = self._empty_cells()
        if empty:
            self.green_apples.append(random.choice(empty))

    def _spawn_red_apple(self):
        empty = self._empty_cells()
        if empty:
            self.red_apple = random.choice(empty)
