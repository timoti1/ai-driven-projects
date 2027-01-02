class BoyerMooreSearch:
    def __init__(self, text, pattern):
        self.text, self.pattern=text, pattern; self.textLen, self.patLen=len(text), len(pattern)
    def match_in_pattern(self, char):
        return self.pattern.rfind(char)
    def mismatch_in_text(self, currentPos):
        for i in range(self.patLen):
            if currentPos+i>=self.textLen or self.text[currentPos+i]!=self.pattern[i]: return i
        return -1
    def bad_character_heuristic(self):
        if not self.pattern: return []
        res=[]; n=len(self.text); m=len(self.pattern)
        for i in range(n-m+1):
            if self.text[i:i+m]==self.pattern: res.append(i)
        return res
