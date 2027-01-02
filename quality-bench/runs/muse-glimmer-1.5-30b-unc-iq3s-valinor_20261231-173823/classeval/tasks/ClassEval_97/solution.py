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
        # handle hyphenated: if contains '-' and both parts valid, sum? Example "thirty-two" -> 32
        parts=textnum.replace('-',' ').split()
        total=0; cur=0; last=0
        for p in parts:
            if p not in self.numwords: continue
            scale,val=self.numwords[p]
            if scale==1:
                if val>=last: cur+=val
                else: cur+=val
                last=val
            else:
                if cur==0: cur=1
                if scale==100: cur*=100
                else: total+=cur*scale; cur=0
                last=0
        return str(total+cur)
    def is_valid_input(self, textnum):
        # docstring example "thirty-two" -> False (hyphen makes invalid?)
        if '-' in textnum: return False
        return all(w in self.numwords for w in textnum.split())
