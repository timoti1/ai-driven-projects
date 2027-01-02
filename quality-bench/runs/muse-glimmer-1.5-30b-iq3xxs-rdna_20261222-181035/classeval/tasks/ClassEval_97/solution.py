
class Words2Numbers:
    def __init__(self):
        self.numwords={}; self.units=["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"]
        self.tens=["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]
        self.scales=["hundred","thousand","million","billion","trillion"]
        self.numwords["and"]=(1,0)
        for idx,word in enumerate(self.units): self.numwords[word]=(1,idx)
        for idx,word in enumerate(self.tens): self.numwords[word]=(1,idx*10)
        for idx,word in enumerate(self.scales): self.numwords[word]=(10**(idx*3 or 2),0)
        self.ordinal_words={'first':1,'second':2,'third':3,'fifth':5,'eighth':8,'ninth':9,'twelfth':12}
        self.ordinal_endings=[('ieth','y'),('th','')]
    def text2int(self, textnum):
        result=0; current=0
        for word in textnum.replace('-',' ').lower().split():
            if word in self.ordinal_words: word=self.units[self.ordinal_words[word]]
            elif word.endswith('th') and word[:-2] in self.numwords: word=word[:-2]
            elif word.endswith('ieth') and word[:-4]+'y' in self.numwords: word=word[:-4]+'y'
            if word=='and': continue
            if word in self.numwords:
                scale, val=self.numwords[word]
                if scale>1: current=current*scale+val if val else current*scale
                else: current+=val
                if scale>10: result+=current; current=0
            else: return "0"
        return str(result+current)
    def is_valid_input(self, textnum):
        return all(w in self.numwords or w in self.ordinal_words for w in textnum.lower().split())
