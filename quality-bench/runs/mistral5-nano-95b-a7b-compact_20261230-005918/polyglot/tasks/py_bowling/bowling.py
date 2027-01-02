class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if not isinstance(pins, int) or isinstance(pins, bool) or not 0 <= pins <= 10:
            raise ValueError("invalid ball throw: pins must be between 0 and 10")
        index = len(self.rolls)
        frame = 0
        position = index
        for _ in range(9):
            if position >= len(self.rolls):
                break
            if self.rolls[position] == 10:
                if position == index:
                    frame += 1
                position += 1
            else:
                if position + 1 < len(self.rolls):
                    position += 2
                else:
                    position += 1
                if position == index or position > index:
                    frame += 1
        tenth_start = position
        in_tenth = index - tenth_start
        if in_tenth >= 3:
            raise ValueError("game is already over")
        if in_tenth == 2:
            first = self.rolls[tenth_start]
            second = self.rolls[tenth_start + 1]
            if first == 10 or first + second == 10:
                pass
            else:
                raise IndexError("cannot throw bonus with an open tenth frame")
        self.rolls.append(pins)

    def score(self):
        rolls = self.rolls
        index = 0
        total = 0
        for frame in range(9):
            if index >= len(rolls):
                raise ValueError("game not complete")
            if rolls[index] == 10:
                if index + 2 >= len(rolls):
                    raise ValueError("game not complete")
                total += 10 + rolls[index + 1] + rolls[index + 2]
                index += 1
            else:
                if index + 1 >= len(rolls):
                    raise ValueError("game not complete")
                if rolls[index] + rolls[index + 1] == 10:
                    if index + 2 >= len(rolls):
                        raise ValueError("game not complete")
                    total += 10 + rolls[index + 2]
                else:
                    total += rolls[index] + rolls[index + 1]
                index += 2
        remaining = rolls[index:]
        if len(remaining) < 2:
            raise ValueError("game not complete")
        if remaining[0] == 10 and len(remaining) < 3:
            raise ValueError("game not complete")
        if len(remaining) > 3:
            raise ValueError("game not complete")
        total += sum(remaining)
        return total
