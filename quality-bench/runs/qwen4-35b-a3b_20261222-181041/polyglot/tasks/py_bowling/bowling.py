class BowlingGame:
    def __init__(self):
        self._rolls = []
        self._frame = 0        # 0-based current frame
        self._first_pins = 0   # pins in first ball of current frame
        self._ball_in_frame = 0  # 0 or 1 -> next ball; 2 means bonus ball earned (10th)
        self._done = False

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError(f"Invalid roll: {pins} pins")
        if self._done:
            raise ValueError("Cannot roll after the game is finished")

        self._rolls.append(pins)

        if self._frame < 9:
            if self._ball_in_frame == 0:
                self._first_pins = pins
                self._ball_in_frame = 1
                if pins == 10:  # strike
                    self._next_frame()
            else:
                if self._first_pins + pins > 10:
                    raise ValueError("Invalid roll: more than ten pins in a frame")
                self._next_frame()
        else:
            # tenth frame
            if self._ball_in_frame == 0:
                self._first_pins = pins
                self._ball_in_frame = 1
                if pins == 10 or pins + 0 == 10:
                    pass  # bonus ball earned below
            else:
                if self._ball_in_frame == 1:
                    # second ball of tenth frame
                    if self._first_pins == 10 or self._first_pins + pins == 10:
                        self._ball_in_frame = 2  # bonus ball
                    else:
                        self._done = True
                else:
                    self._done = True

    def _next_frame(self):
        self._frame += 1
        self._ball_in_frame = 0
        if self._frame == 10:
            self._done = True

    def score(self):
        if not self._done:
            raise ValueError("Score cannot be taken until the end of the game")
        rolls = self._rolls
        score = 0
        i = 0
        for _ in range(10):
            if rolls[i] == 10:
                score += 10 + rolls[i + 1] + rolls[i + 2]
                i += 1
            else:
                score += rolls[i] + rolls[i + 1]
                if rolls[i] + rolls[i + 1] == 10:
                    score += rolls[i + 2]
                i += 2
        return score