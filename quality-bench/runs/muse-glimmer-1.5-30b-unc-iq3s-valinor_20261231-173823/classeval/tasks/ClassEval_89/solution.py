import random
class TwentyFourPointGame:
    def __init__(self): self.nums=[]
    def _generate_cards(self): self.nums=[random.randint(1,9) for _ in range(4)]
    def get_my_cards(self): self._generate_cards(); return self.nums
    def answer(self, expression): return self.evaluate_expression(expression)
    def evaluate_expression(self, expression):
        try: return abs(eval(expression)-24)<1e-9
        except: return False
