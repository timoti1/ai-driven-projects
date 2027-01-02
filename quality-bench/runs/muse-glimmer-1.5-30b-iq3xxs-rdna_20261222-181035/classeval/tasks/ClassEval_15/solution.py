
class BoyerMooreSearch:
    def __init__(self, text, pattern):
        self.text, self.pattern=text, pattern
        self.textLen, self.patLen=len(text), len(pattern)
    def match_in_pattern(self, char):
        idx=-1
        for i,c in enumerate(self.pattern):
            if c==char: idx=i
        return idx
    def mismatch_in_text(self, currentPos):
        for i in range(self.patLen):
            pos=currentPos+i
            if pos>=self.textLen or self.text[pos]!=self.pattern[i]: return i
        return -1
    def bad_character_heuristic(self):
        res=[]
        if not self.pattern or not self.text: return res
        for i in range(len(self.text)-self.patLen+1):
            if self.text[i:i+self.patLen]==self.pattern: res.append(i)
        return res
