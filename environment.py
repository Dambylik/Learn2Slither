import random

class Environment:
    def __init__(self):
        """
        Initialize the board dimensions and game constants.
        """
        self.width = 10
        self.height = 10

        # Variables to track the snake's body coordinates
        self.snake = []
        # the locations of the 2 green and the 1 red apples
        self.green_apples = []
        self.red_apple = None. # will be tuple like (5, 5)
        self.done = False


    def reset(self):
        """
        Start a new training session.
        """
        self.done = False
        self._place_snake()   # place length 3 snake randomly and contiguously
        self._place_apples()  # place 2 green, 1 red in random empty cells

        # Must return the initial observation for the agent
        return self.get_state()


    def step(self, action):
        """
        Execute one action (UP, DOWN, LEFT, RIGHT).
        Returns: (new_state, reward, done)
        """
        # 1. Calculate new head position based on action
        # 2. Check for wall collision or self-collision -> Game Over
        # 3. Check for apples -> update length, spawn new apples, or Game Over if length drops to 0
        # 4. Move the snake's body coordinates
        # 5. Calculate the reward based on what happened

        return self._get_state(), reward, self.done


    def _get_state(self):
        """
        Calculate the agent's vision.
        Returns the 4 directional rays from the head (W, H, S, G, R, 0)
        """
        pass


    def _place_snake(self):
        """
        Randomly places a 3-segment contiguous snake on the 10x10 board
        """
        while True:
            # start from random point
            head_x = random.randint(0, self.width - 1)
            head_y = random.randint(0, self.height - 1)

            #pick a random direction (0:UP, 1:DOWN, 2:LEFT, 3:RIGHT)
            direction = random.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])

            # ??? to check : calculate the coordiantes for the middle segment and the tail
            mid_x = head_x + direction[0]
            mid_y = head_y + direction[1]
            tail_x = mid_x + direction[0]
            tail_y = mid_y + direction[1]

            # Check if all parts are inside the 10x10 board boundaries
            if (0 <= tail_x < self.width and 0 <= tail_y < self.height and
            0 <= mid_x < self.width and 0 <= mid_y < self.height):
            
            # If valid, assign to the snake list and exit the loop
            self.snake = [(head_x, head_y), (mid_x, mid_y), (tail_x, tail_y)]
            break


    def _place_apples(self):
        """
        Helper function to randomly place missing apples on empty cells.
        """
        pass