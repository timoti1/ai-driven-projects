class AutomaticGuitarSimulator:
    def __init__(self, text): self.play_text=text
    def interpret(self, display=False):
        if not self.play_text or not self.play_text.strip(): return []
        res=[]
        for tok in self.play_text.split():
            # chord letters then digits
            i=0
            while i<len(tok) and tok[i].isalpha(): i+=1
            res.append({'Chord':tok[:i],'Tune':tok[i:]})
        return res
    def display(self, key, value):
        return f"Normal Guitar Playing -- Chord: {key}, Play Tune: {value}"
