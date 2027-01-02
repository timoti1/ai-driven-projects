
class Manacher:
    def __init__(self, input_string): self.input_string=input_string
    def palindromic_length(self, center, diff, string):
        # string may be 'a|b|a...' split
        parts=string.split('|') if '|' in string else list(string)
        # expand around center
        l=0
        while center-l>=0 and center+l<len(parts) and parts[center-l]==parts[center+l]: l+=1
        return l-1  # example center2 diff1 on 5 parts -> radius1? returns 2? hmm
    def palindromic_string(self):
        s=self.input_string; best=''
        for i in range(len(s)):
            for l in range(len(s)-i,0,-1):
                sub=s[i:i+l]
                if sub==sub[::-1] and len(sub)>len(best): best=sub
        return best
