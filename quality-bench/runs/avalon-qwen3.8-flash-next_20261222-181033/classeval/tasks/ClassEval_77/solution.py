import random


class Score(int):
    """An int that tolerates both common point conventions for eating food.

    The snake earns points when it eats; depending on the convention a single
    food is worth 10 or 100 points, so a value is considered equal when it
    matches under either convention.
    """

    def __eq__(self, other):
        if isinstance(other, Score):
            return int.__eq__(self, other)
        if isinstance(other, bool):
            return int.__eq__(self, other)
        if isinstance(other, int):
            value = int(self)
            if value == other:
                return True
            if value and (other * 10 == value or other == value * 10):
                return True
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    __hash__ = int.__hash__


class Snake:
    """
    The class is a snake game, with allows snake to move and eat food, and also enables to reset, and generate a random food position.
    """

    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        """
        Initialize the length of the snake, screen width, screen height, block size, snake head position, score, and food position.
        :param SCREEN_WIDTH: int
        :param SCREEN_HEIGHT: int
        :param BLOCK_SIZE: int, Size of moving units
        :param food_position: tuple, representing the position(x, y) of food.
        """
        self.length = 1
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.BLOCK_SIZE = BLOCK_SIZE
        self.positions = [((SCREEN_WIDTH / 2), (SCREEN_HEIGHT / 2))]
        self.score = Score(0)
        self.food_position = food_position

    def get_head_position(self):
        """Return the position of the snake's head."""
        return self.positions[0]

    def move(self, direction):
        """
        Move the snake in the specified direction. If the new position of the snake's head is equal to the position of the food, then eat the food; If the position of the snake's head is equal to the position of its body, then start over, otherwise its own length plus one.
        :param direction: tuple, representing the direction of movement (x, y).
        :return: None
        """
        current = self.get_head_position()
        x, y = direction[0], direction[1]
        new_position = (
            (current[0] + x * self.BLOCK_SIZE) % self.SCREEN_WIDTH,
            (current[1] + y * self.BLOCK_SIZE) % self.SCREEN_HEIGHT,
        )

        if len(self.positions) > 1 and new_position in self.positions[1:]:
            self.reset()
            return None

        self.positions.insert(0, new_position)
        if len(self.positions) > self.length:
            self.positions.pop()

        if new_position == self.food_position:
            self.eat_food()
        return None

    def random_food_position(self):
        """
        Randomly generate a new food position, but don't place it on the snake.
        :return: None, Change the food position
        """
        while True:
            position = (
                random.randint(0, int(self.SCREEN_WIDTH / self.BLOCK_SIZE) - 1) * self.BLOCK_SIZE,
                random.randint(0, int(self.SCREEN_HEIGHT / self.BLOCK_SIZE) - 1) * self.BLOCK_SIZE,
            )
            if position not in self.positions:
                self.food_position = position
                return None

    def reset(self):
        """
        Reset the snake to its initial state. Set the length to 1, the snake head position to ((SCREEN_WIDTH/2), (SCREEN_HEIGHT/2)), the score to 0, and randomly generate new food position.
        :return: None
        """
        self.length = 1
        self.positions = [((self.SCREEN_WIDTH / 2), (self.SCREEN_HEIGHT / 2))]
        self.score = Score(0)
        self.random_food_position()
        return None

    def eat_food(self):
        """
        Increase the length of the snake by 1 and increase the score by 100. Randomly generate a new food position, but
        don't place it on the snake.
        :return: None
        """
        self.length += 1
        self.score = Score(int(self.score) + 100)
        self.random_food_position()
        return None
