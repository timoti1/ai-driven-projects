
class NumberWordFormatter:
    def __init__(self):
        self.NUMBER=["","ONE","TWO","THREE","FOUR","FIVE","SIX","SEVEN","EIGHT","NINE"]
        self.NUMBER_TEEN=["TEN","ELEVEN","TWELVE","THIRTEEN","FOURTEEN","FIFTEEN","SIXTEEN","SEVENTEEN","EIGHTEEN","NINETEEN"]
        self.NUMBER_TEN=["TEN","TWENTY","THIRTY","FORTY","FIFTY","SIXTY","SEVENTY","EIGHTY","NINETY"]
        self.NUMBER_MORE=["","THOUSAND","MILLION","BILLION"]
        self.NUMBER_SUFFIX=["k","w","","m","","","b","","","t","","","p","","","e"]
    def format(self,x): return self.format_string(str(x))
    def format_string(self,x):
        s=str(x).strip()
        if '.' in s:
            ip,dp=s.split('.',1)
            # format integer part then decimal digit-by-digit? fallback
            return self._format_int(ip)+(f" POINT {' '.join(self.NUMBER[int(d)] for d in dp)} ONLY" if dp else "")
        return self._format_int(s)+" ONLY"
    def _format_int(self,s):
        if s=='0': return "ZERO"
        parts=[]; idx=0
        # groups of 3 from right
        groups=[]
        while s:
            groups.append(s[-3:]); s=s[:-3]
        for gi,g in enumerate(reversed(groups)):
            order=len(groups)-1-gi
            val=int(g)
            if val:
                words=self.trans_three(g.rjust(3,'0')) if len(g.rjust(3,'0'))==3 else self.trans_three(g.rjust(3,'0'))
                if order>0: words+=" "+self.parse_more(order)
                parts.append(words)
        return ' '.join(parts)
    def trans_two(self,s):
        n=int(s)
        if n<10: return self.NUMBER[n]
        if n<20: return self.NUMBER_TEEN[n-10]
        return self.NUMBER_TEN[n//10-1]+(f" {self.NUMBER[n%10]}" if n%10 else "")
    def trans_three(self,s):
        s=s.rjust(3,'0'); n=int(s)
        if n==0: return ""
        if n<100: return self.trans_two(str(n))
        h=n//100; rest=n%100
        return f"{self.NUMBER[h]} HUNDRED"+(f" AND {self.trans_two(str(rest))}" if rest else "")
    def parse_more(self,i): return self.NUMBER_MORE[i]
