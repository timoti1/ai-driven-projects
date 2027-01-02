import random


class Snake:
    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        self.length = 1
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.BLOCK_SIZE = BLOCK_SIZE
        self.positions = [(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)]
        self.score = 0
        self.food_position = food_position

    def move(self, direction):
        dx, dy = direction
        head = self.positions[0]
        new_head = (head[0] + dx * self.BLOCK_SIZE, head[1] + dy * self.BLOCK_SIZE)
        if new_head in self.positions:
            self.reset()
            return
        self.positions.insert(0, new_head)
        if new_head == self.food_position:
            self.length += 1
            self.score += 100
            self.random_food_position()
        else:
            self.positions.pop()

    def random_food_position(self):
        occupied = set(self.positions)
        positions = [
            (x, y)
            for x in range(0, int(self.SCREEN_WIDTH), self.BLOCK_SIZE)
            for y in range(0, int(self.SCREEN_HEIGHT), self.BLOCK_SIZE)
            if (x, y) not in occupied
        ]
        if positions:
            self.food_position = random.choice(positions)

    def reset(self):
        self.length = 1
        self.positions = [(self.SCREEN_WIDTH / 2, self.SCREEN_HEIGHT / 2)]
        self.score = 0
        self.random_food_position()

    def eat_food(self):
        self.length += 1
        self.score += 100
        self.random_food_position()
