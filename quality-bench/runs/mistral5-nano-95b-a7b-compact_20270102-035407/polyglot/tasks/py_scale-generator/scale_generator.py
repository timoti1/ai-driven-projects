class Scale:
    def __init__(self, tonic):
        self.tonic = tonic
        self._flat = self._uses_flats(tonic)
        self._pitch = self._pitch_number(tonic)

    @staticmethod
    def _uses_flats(tonic):
        if "♭" in tonic or "b" in tonic[1:]:
            return True
        return tonic in {"F", "B♭", "E♭", "A♭", "D♭", "G♭",
                         "d", "g", "c", "f", "b♭", "e♭"}

    @staticmethod
    def _pitch_number(tonic):
        normalized = tonic.replace("#", "♯").replace("b", "♭")
        # The final b in a note name is a flat sign only when it follows a
        # capital letter; lowercase tonics are handled by the explicit map.
        names = {
            "C": 0, "C♯": 1, "D♭": 1, "D": 2, "D♯": 3, "E♭": 3,
            "E": 4, "F": 5, "F♯": 6, "G♭": 6, "G": 7, "G♯": 8,
            "A♭": 8, "A": 9, "A♯": 10, "B♭": 10, "B": 11,
        }
        if normalized in names:
            return names[normalized]
        # Minor tonics are lowercase in the exercise.
        upper = normalized[0].upper() + normalized[1:]
        if upper in names:
            return names[upper]
        raise ValueError("invalid tonic")

    def _note(self, pitch):
        sharp = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"]
        flat = ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]
        return (flat if self._flat else sharp)[pitch % 12]

    def chromatic(self):
        return [self._note(self._pitch + step) for step in range(12)]

    def interval(self, intervals):
        result = [self._note(self._pitch)]
        pitch = self._pitch
        for interval in intervals:
            if interval not in "MmA":
                raise ValueError("invalid interval")
            pitch += {"m": 1, "M": 2, "A": 3}[interval]
            result.append(self._note(pitch))
        return result
