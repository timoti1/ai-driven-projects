SHARPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]

STEPS = {"m": 1, "M": 2, "A": 3}


class Scale:
    def __init__(self, tonic):
        tonic = str(tonic).strip().replace("♭", "b").replace("♯", "#")
        is_flat = tonic.lower().endswith("b") and (len(tonic) > 1 or tonic == "b")
        letter = tonic[0].upper()
        has_accidental = len(tonic) > 1
        if is_flat:
            self.notes = FLATS
            self.name = letter + "b"
        else:
            self.notes = SHARPS
            self.name = letter + ("#" if has_accidental and tonic[1] == "#" else "")
        self.index = self.notes.index(self.name)

    def chromatic(self):
        return self.notes[self.index:] + self.notes[:self.index]

    def interval(self, intervals):
        result = [self.name]
        index = self.index
        for step in intervals:
            index = (index + STEPS[step]) % 12
            result.append(self.notes[index])
        return result
