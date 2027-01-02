import random


class Snake:
    """
    The class is a snake game, with allows snake to move and eat food, and also enables to reset, and generat a random food position.
    """

    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        """
        Initialize the snake game.
        """
        self.length = 1
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.BLOCK_SIZE = BLOCK_SIZE
        self.positions = [((SCREEN_WIDTH / 2), (SCREEN_HEIGHT / 2))]
        self.score = 0
        self.food_position = food_position

    def move(self, direction):
        """
        Move the snake in the specified direction.
        """
        dx, dy = direction
        head = self.positions[0]
        new_head = (head[0] + dx * self.BLOCK_SIZE, head[1] + dy * self.BLOCK_SIZE)
        if new_head == self.food_position:
            self.positions.insert(0, new_head)
            self.score += 10
            self.random_food_position()
            return
        if new_head in self.positions:
            self.reset()
            return
        self.positions.insert(0, new_head)
        self.positions.pop()

    def random_food_position(self):
        """
        Randomly generate a new food position, not on the snake.
        """
        width = int(self.SCREEN_WIDTH / self.BLOCK_SIZE)
        height = int(self.SCREEN_HEIGHT / self.BLOCK_SIZE)
        while True:
            pos = (random.randint(0, width - 1), random.randint(0, height - 1))
            if pos not in self.positions:
                self.food_position = pos
                return

    def reset(self):
        """
        Reset the snake to its initial state.
        """
        self.length = 1
        self.positions = [((self.SCREEN_WIDTH / 2), (self.SCREEN_HEIGHT / 2))]
        self.score = 0
        self.random_food_position()

    def eat_food(self):
        """
        Increase the length of the snake by 1 and increase the score,
        then generate a new food position.
        """
        self.length += 1
        self.score += 10
        self.random_food_position()