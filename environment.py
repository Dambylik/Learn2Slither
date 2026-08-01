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
        self.red_apple = None # will be tuple like (5, 5)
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
        
        directions = {
            0: (0, -1), #UP
            1: (-1, 0), #LEFT
            2: (0, 1), #DOWN
            3: (1, 0) #RIGHT
        }
        dir_x, dir_y = directions[action]
        
        # calculate the New Head
        head_x, head_y = self.snake[0]
        new_head = (head_x + dir_x, head_y + dir_y)
        
        # Default reward for a normal move (small penalty to discourage infinite looping)
        reward = -1
        
        # 2. Check Fatal Collisions (Walls or Self)
        if(new_head[0] < 0 or new_head[0] >= self.width or
           new_head[1] < 0 or new_head[1] >= self.height or
           new_head in self.snake[:-1]): # If self.snake = [Head, Body, Tail], then self.snake[:-1] outputs [Head, Body]
            self.done = True
            reward = -100  # Penalty for dying
            return self._get_state(), reward, self.done

        # 3. Move the Snake
        self.snake.insert(0, new_head) #put new_head at the very front of the list, shifting all existing items one spot to the right

        # 4. Handle Eating Logic
        if new_head in self.green_apples:
            reward = 10
            self.green_apples.remove(new_head)
            self._replace_missing_apple() 
            #We do NOT pop the tail, so the snake grows by 1
        
        elif new_head == self.red_apple:
            reward = -10
            self.red_apple = None
            self._replace_missing_apple()
            # Remove the tail (normal move) PLUS one more to shrink by 1
            self.snake.pop()
            if len(self.snake) > 0:
                self.snake.pop()
            # Game over if length drops to 0
            if len(self.snake) == 0:
                self.done = True
                reward = -100
        else:
            # Normal move to an empty square
            self.snake.pop()
            
        return self._get_state(), reward, self.done
        
        
    def _get_state(self):
        """
        Calculate the agent's vision.
        Returns the 4 directional rays from the head (W, H, S, G, R, 0)
        """
        # Order matters: UP, LEFT, DOWN, RIGHT
        directions = [(0, -1), (-1, 0), (0, 1), (1, 0)]
        vision = []
        # We start looking from the head
        head_x, head_y = self.snake[0]
        
        for dir_x, dir_y in directions:
            ray = ""
            curr_x, curr_y = head_x, head_y
            
            # 2. Wall check (The Exit)
            if (curr_x < 0 or curr_x >= self.width or
                curr_y < 0 or curr_y >= self.height):
                ray += "W"
                break
            
            # 3. Item check
            current_pos = (curr_x, curr_y)
            
            if current_pos in self.snake:
                ray += "S"
            elif current_pos in self.green_apples:
                ray += "G"
            elif current_pos == self.red_apple:
                ray += "R"
            else:
                ray += 0
                
            vision.append(ray)
        return tuple(vision) # Return as a tuple so it can be used as a dictionary key later for the Q-table
            
            

    def _place_snake(self):
        """
        Randomly places a 3-segment contiguous snake on the 10x10 board
        """
        while True:
            # start from random point
            head_x = random.randint(0, self.width - 1)
            head_y = random.randint(0, self.height - 1)

            #pick a random direction (0:UP, 1:LEFT, 2:DOWN, 3:RIGHT)
            direction = random.choice([(0, -1), (-1, 0), (0, 1), (1, 0)])

            # snake must be exactly 3 cells long and contiguous (connected together)
            mid_x = head_x + direction[0]
            mid_y = head_y + direction[1]
            tail_x = mid_x + direction[0]
            tail_y = mid_y + direction[1]

            # Check if all parts are inside the 10x10 board boundaries
            if (0 <= tail_x < self.width and 0 <= tail_y < self.height and
            0 <= mid_x < self.width and 0 <= mid_y < self.height):
            # If valid, assign to the snake list and exit the loop
                self.snake = [(head_x, head_y), (mid_x, mid_y), (tail_x, tail_y)]
                self.length = 3
            break


    def _place_apples(self):
        """
        Place 2 green apples and 1 red apple on empty cells.
        """
        # Reset current apples
        self.green_apples = []
        self.red_apple = None
        
        # Generate grid and filter empty cells (List Comprehension)
        empty_cells = [(x, y) for x in range(self.width) for y in range(self.height) if (x, y) not in self.snake]
        
        # Select exactly 3 unique coordinates
        chosen_cells = random.sample(empty_cells, 3)

        # Assign to game variables
        self.green_apples = [chosen_cells[0], chosen_cells[1]]
        self.red_apple = chosen_cells[2]