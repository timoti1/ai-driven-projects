
class BowlingGame:
    def __init__(self):
        self.rolls=[]
    def roll(self, pins):
        self.rolls.append(pins)
    def score(self):
        score=0; idx=0
        for frame in range(10):
            if frame==9:
                score+=sum(self.rolls[idx:]); break
            if self.rolls[idx]==10:
                score+=10+self.rolls[idx+1]+self.rolls[idx+2]; idx+=1
            else:
                score+=self.rolls[idx]+self.rolls[idx+1]
                if self.rolls[idx]+self.rolls[idx+1]==10: score+=self.rolls[idx+2]
                idx+=2
        return score
