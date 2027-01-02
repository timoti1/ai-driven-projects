class Manacher:
    def __init__(self, input_string): self.input_string=input_string
    def palindromic_length(self, center, diff, string):
        parts=string.split('|')
        # center index in parts, diff radius?
        length=0
        while center-length-1>=0 and center+length+1 < len(parts) and parts[center-length-1]==parts[center+length+1] and length<diff:
            length+=1
        return length
    def palindromic_string(self):
        s=self.input_string; best=''
        for i in range(len(s)):
            for j in range(i+1,len(s)+1):
                sub=s[i:j]
                if sub==sub[::-1] and len(sub)>len(best): best=sub
        return best
