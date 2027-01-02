class BoyerMooreSearch:
    def __init__(self, text, pattern):
        self.text, self.pattern = text, pattern
        self.textLen, self.patLen = len(text), len(pattern)

    def match_in_pattern(self, char):
        return self.pattern.rfind(char)

    def mismatch_in_text(self, currentPos):
        for i, char in enumerate(self.pattern):
            if currentPos + i >= self.textLen or self.text[currentPos + i] != char:
                return currentPos + i
        return -1

    def bad_character_heuristic(self):
        if not self.pattern:
            return list(range(self.textLen + 1))
        return [
            i for i in range(self.textLen - self.patLen + 1)
            if self.text.startswith(self.pattern, i)
        ]
