
class AutomaticGuitarSimulator:
    def __init__(self, text): self.play_text=text
    def interpret(self, display=False):
        if not self.play_text or not self.play_text.strip(): return []
        result=[]
        for token in self.play_text.split():
            # split chord (letters) and tune (digits)
            i=0
            while i<len(token) and token[i].isalpha(): i+=1
            chord=token[:i]; tune=token[i:]
            result.append({'Chord':chord,'Tune':tune})
            if display: self.display(chord,tune)
        return result
    def display(self, key, value):
        msg=f"Normal Guitar Playing -- Chord: {key}, Play Tune: {value}"
        print(msg)
        return msg
