class Scale:
    SHARP = ["A", "A♯", "B", "C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯"]
    FLAT = ["A", "B♭", "B", "C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭"]
    SHARP_TONICS = {"G", "D", "A", "E", "B", "F♯", "e", "b", "f♯", "c♯", "g♯", "d♯", "C", "a"}

    def __init__(self, tonic):
        self.tonic = tonic.replace("#", "♯")
        self.use_sharps = tonic in self.SHARP_TONICS
        notes = self.SHARP if self.use_sharps else self.FLAT
        normalized = tonic[0].upper() + tonic[1:]
        normalized = normalized.replace("#", "♯")
        if normalized not in notes:
            raise ValueError(f"invalid tonic: {tonic}")
        self.start = notes.index(normalized)
        self.notes = notes

    def chromatic(self):
        return [self.notes[(self.start + offset) % 12] for offset in range(12)]

    def interval(self, intervals):
        result = [self.notes[self.start]]
        index = self.start
        steps = {"m": 1, "M": 2, "A": 3}
        for interval in intervals:
            if interval not in steps:
                raise ValueError(f"invalid interval: {interval}")
            index = (index + steps[interval]) % 12
            result.append(self.notes[index])
        return result
