
import random
class Snake:
    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        self.SCREEN_WIDTH=SCREEN_WIDTH; self.SCREEN_HEIGHT=SCREEN_HEIGHT; self.BLOCK_SIZE=BLOCK_SIZE
        self.length=1; self.positions=[((SCREEN_WIDTH/2),(SCREEN_HEIGHT/2))]; self.score=0; self.food_position=food_position
    def move(self, direction):
        new_head=(self.positions[0][0]+direction[0], self.positions[0][1]+direction[1])
        self.positions.insert(0,new_head)
        if new_head==self.food_position: self.eat_food()
        elif len(self.positions)>self.length: self.positions=self.positions[:self.length]
    def random_food_position(self):
        while True:
            pos=(random.randint(0,self.SCREEN_WIDTH), random.randint(0,self.SCREEN_HEIGHT))
            if pos not in self.positions: self.food_position=pos; break
    def reset(self):
        self.length=1; self.positions=[((self.SCREEN_WIDTH/2),(self.SCREEN_HEIGHT/2))]; self.score=0; self.random_food_position()
    def eat_food(self):
        self.length+=1; self.score+=10; self.random_food_position()
