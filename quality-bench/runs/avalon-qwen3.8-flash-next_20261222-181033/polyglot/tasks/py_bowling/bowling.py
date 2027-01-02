def parse(rolls):
    """Parse rolls into frames. Returns (frames, valid, complete)."""
    frames = []
    i = 0
    frame = 1
    n = len(rolls)
    while frame <= 10 and i < n:
        if frame < 10:
            if rolls[i] == 10:
                frames.append([10])
                i += 1
            elif i + 1 >= n:
                frames.append([rolls[i]])
                i += 1
            else:
                if rolls[i] + rolls[i + 1] > 10:
                    return frames, False, False
                frames.append([rolls[i], rolls[i + 1]])
                i += 2
        else:
            rest = list(rolls[i:])
            if len(rest) > 3:
                return frames, False, True
            if len(rest) == 1:
                frames.append(rest)
                return frames, True, False
            if len(rest) == 2:
                if rest[0] != 10 and rest[0] + rest[1] > 10:
                    return frames, False, False
                frames.append(rest)
                return frames, True, (rest[0] != 10 and rest[0] + rest[1] != 10)
            # len(rest) == 3
            if rest[0] == 10:
                if rest[1] != 10 and rest[1] + rest[2] > 10:
                    return frames, False, True
            elif rest[0] + rest[1] != 10:
                return frames, False, True
            frames.append(rest)
            return frames, True, True
        frame += 1
    return frames, True, False


class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if isinstance(pins, bool) or not isinstance(pins, int):
            raise ValueError("pins must be an integer")
        if pins < 0 or pins > 10:
            raise ValueError("Invalid roll: pins must be between 0 and 10")
        _, _, over = parse(self.rolls)
        if over:
            raise ValueError("Cannot roll after game is over")
        test = self.rolls + [pins]
        _, valid, _ = parse(test)
        if not valid:
            raise ValueError("Pin count exceeds pins on the wall")
        self.rolls = test

    def score(self):
        frames, valid, complete = parse(self.rolls)
        if not valid:
            raise ValueError("Pin count exceeds pins on the wall")
        if not complete:
            raise ValueError("Score cannot be taken until the end of the game")
        rolls = self.rolls
        total = 0
        index = 0
        for _ in range(10):
            if rolls[index] == 10:
                total += 10 + rolls[index + 1] + rolls[index + 2]
                index += 1
            elif rolls[index] + rolls[index + 1] == 10:
                total += 10 + rolls[index + 2]
                index += 2
            else:
                total += rolls[index] + rolls[index + 1]
                index += 2
        return total
