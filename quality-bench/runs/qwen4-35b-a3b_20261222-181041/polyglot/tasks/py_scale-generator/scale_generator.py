CHROMATIC_SHARP = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
CHROMATIC_FLAT = ["A", "Bb", "B", "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab"]

# Exact spellings (case-sensitive where it matters) that use flats.
FLAT_TONICS = {"F", "Bb", "Eb", "Ab", "Db", "Gb", "d", "g", "c", "f", "bb", "eb"}
FLAT_NAMES = {"bb", "eb", "db", "gb", "ab", "fb", "b", "e"}  # lowercased names with flats


def _normalize(tonic):
    if len(tonic) == 1:
        return tonic.upper()
    return tonic[0].upper() + tonic[1:].lower()


def _pitch(name):
    base = {"A": 0, "B": 2, "C": 3, "D": 5, "E": 7, "F": 8, "G": 10}
    pitch = base[name[0].upper()]
    for acc in name[1:]:
        if acc == "#":
            pitch += 1
        elif acc == "b":
            pitch -= 1
    return pitch % 12


class Scale:
    def __init__(self, tonic):
        self.tonic = _normalize(tonic)
        if tonic in FLAT_TONICS:
            self._flat = True
        elif tonic.lower() in FLAT_NAMES and tonic.lower() not in {"b", "e"}:
            self._flat = True
        else:
            self._flat = False
        self._chromatic = CHROMATIC_FLAT if self._flat else CHROMATIC_SHARP
        self._pitch_index = _pitch(self.tonic)

    def _start_index(self):
        if self.tonic in self._chromatic:
            return self._chromatic.index(self.tonic)
        return self._pitch_index

    def chromatic(self):
        start = self._start_index()
        return [self._chromatic[(start + i) % 12] for i in range(12)]

    def interval(self, intervals):
        notes = [self.tonic]
        pitch = self._pitch_index
        for ch in intervals:
            step = {"m": 1, "M": 2, "A": 3, "a": 3}.get(ch, 0)
            pitch = (pitch + step) % 12
            notes.append(self._chromatic[pitch])
        return notes