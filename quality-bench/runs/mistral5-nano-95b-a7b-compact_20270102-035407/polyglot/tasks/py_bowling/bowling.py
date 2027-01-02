class BowlingGame:
    def __init__(self):
        self.frames = []
        self.rolls = []

    def roll(self, pins):
        if isinstance(pins, bool) or not isinstance(pins, int) or not 0 <= pins <= 10:
            raise ValueError("pins must be an integer between 0 and 10")

        index = len(self.frames) - 1 if self.frames else 0
        if self.frames:
            last = self.frames[index]
            if index < 9:
                if last[0] == 10 or len(last) == 2:
                    index += 1
            elif last:
                if last[0] == 10:
                    complete = len(last) == 3
                elif len(last) == 1:
                    complete = False
                elif len(last) == 2:
                    complete = sum(last) != 10
                else:
                    complete = True
                if complete:
                    raise ValueError("cannot roll after the game is complete")
            if index >= 10:
                raise ValueError("cannot roll after the game is complete")

        if len(self.frames) <= index:
            self.frames.append([])
        self.frames[index].append(pins)
        self.rolls.append(pins)

    def score(self):
        if len(self.frames) != 10:
            raise ValueError("game is not complete")
        tenth = self.frames[9]
        complete = ((tenth[0] == 10 and len(tenth) == 3)
                    or (tenth[0] != 10 and len(tenth) >= 2
                        and (sum(tenth) != 10 or len(tenth) == 3)))
        if not complete:
            raise ValueError("game is not complete")

        score = 0
        i = 0
        for _ in range(9):
            if self.rolls[i] == 10:
                score += 10 + self.rolls[i + 1] + self.rolls[i + 2]
                i += 1
            elif self.rolls[i] + self.rolls[i + 1] == 10:
                score += 10 + self.rolls[i + 2]
                i += 2
            else:
                score += self.rolls[i] + self.rolls[i + 1]
                i += 2
        return score + sum(tenth)
