class BoyerMooreSearch:
    """Boyer-Moore style pattern search helpers."""

    def __init__(self, text, pattern):
        self.text, self.pattern = text, pattern
        self.textLen, self.patLen = len(text), len(pattern)

    def match_in_pattern(self, char):
        return self.pattern.rfind(char)

    def mismatch_in_text(self, currentPos):
        for index, char in enumerate(self.pattern):
            position = currentPos + index
            if position >= self.textLen or self.text[position] != char:
                return index
        return -1

    def bad_character_heuristic(self):
        if not self.pattern:
            return []
        positions = []
        start = 0
        while True:
            position = self.text.find(self.pattern, start)
            if position < 0:
                break
            positions.append(position)
            start = position + 1
        return positions
