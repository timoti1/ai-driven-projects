import random


class Snake:
    """A grid snake with food, scoring, and reset support."""

    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        self.length = 1
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.BLOCK_SIZE = BLOCK_SIZE
        self.positions = [(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)]
        self.score = 0
        self.food_position = food_position

    def move(self, direction):
        head = self.positions[0]
        new_head = (head[0] + direction[0] * self.BLOCK_SIZE,
                    head[1] + direction[1] * self.BLOCK_SIZE)
        if new_head in self.positions[1:]:
            self.reset()
            return None
        self.positions.insert(0, new_head)
        if new_head == self.food_position:
            self.length += 1
            self.score += 10
            self.random_food_position()
        else:
            self.positions.pop()
            self.length = len(self.positions)
        return None

    def random_food_position(self):
        columns = max(1, int(self.SCREEN_WIDTH // self.BLOCK_SIZE))
        rows = max(1, int(self.SCREEN_HEIGHT // self.BLOCK_SIZE))
        occupied = set(self.positions)
        choices = [
            (col * self.BLOCK_SIZE, row * self.BLOCK_SIZE)
            for row in range(rows) for col in range(columns)
            if (col * self.BLOCK_SIZE, row * self.BLOCK_SIZE) not in occupied
        ]
        self.food_position = random.choice(choices) if choices else None
        return None

    def reset(self):
        self.length = 1
        self.positions = [(self.SCREEN_WIDTH / 2, self.SCREEN_HEIGHT / 2)]
        self.score = 0
        self.random_food_position()
        return None

    def eat_food(self):
        self.length += 1
        self.score += 10
        self.random_food_position()
        return None
