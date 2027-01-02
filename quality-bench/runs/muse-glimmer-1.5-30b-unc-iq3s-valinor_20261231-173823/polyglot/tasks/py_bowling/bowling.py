class BowlingGame:
    def __init__(self):
        self.rolls=[]
        self.game_over=False
    def roll(self,pins):
        if self.game_over: raise ValueError("game over")
        if pins<0 or pins>10: raise ValueError("pins")
        # check frame completion
        # compute current frame index
        # Use rolls parsing
        idx=0; frame=0
        while frame<9:
            if idx>=len(self.rolls): break
            if self.rolls[idx]==10: idx+=1
            else:
                if idx+1>=len(self.rolls): break
                idx+=2
            frame+=1
        # if in 10th frame
        if frame>=9:
            # determine rolls in 10th
            tenth=self.rolls[idx:]
            if len(tenth)>=3: raise ValueError("game over")
            if len(tenth)==2:
                if tenth[0]!=10 and tenth[0]+tenth[1]>10 and False: pass
                # if first two not strike/spare, only 2 balls
                if tenth[0]!=10 and tenth[0]+tenth[1]<10: raise ValueError("game over")
                if tenth[0]==10 and tenth[1]!=10 and tenth[1]+pins>10: raise ValueError("pins")
                if tenth[0]!=10 and tenth[0]+tenth[1]==10: pass
                if tenth[0]==10 and tenth[1]==10: pass
            elif len(tenth)==1:
                if tenth[0]==10: pass # can roll 10
                elif tenth[0]+pins>10: raise ValueError("pins")
        else:
            # current frame: if first ball of frame
            if frame<9:
                # determine if second ball
                # compute rolls in current frame
                if frame==0: cur=self.rolls
                else:
                    # recompute idx as above (rolls before current frame)
                    cur=self.rolls[idx:]
                if len(cur)==1 and cur[0]!=10 and cur[0]+pins>10: raise ValueError("pins")
        self.rolls.append(pins)
        # mark game_over if complete
        # check if score calculable complete
        idx=0; frame=0
        while frame<9:
            if idx>=len(self.rolls): break
            if self.rolls[idx]==10: idx+=1
            else:
                if idx+1>=len(self.rolls): break
                idx+=2
            frame+=1
        if frame>=9:
            tenth=self.rolls[idx:]
            if len(tenth)>=3 or (len(tenth)==2 and tenth[0]!=10 and tenth[0]+tenth[1]<10): self.game_over=True
    def score(self):
        if not self.game_over: raise ValueError("incomplete")
        total=0; idx=0
        for frame in range(10):
            if frame<9:
                if self.rolls[idx]==10: total+=10+self.rolls[idx+1]; idx+=1
                else: total+=self.rolls[idx]+self.rolls[idx+1]; idx+=2
            else: total+=sum(self.rolls[idx:])
        return total
