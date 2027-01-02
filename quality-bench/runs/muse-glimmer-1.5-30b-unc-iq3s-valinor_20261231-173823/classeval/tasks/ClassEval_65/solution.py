class NumberWordFormatter:
    def __init__(self):
        self.NUMBER=["","ONE","TWO","THREE","FOUR","FIVE","SIX","SEVEN","EIGHT","NINE"]
        self.NUMBER_TEEN=["TEN","ELEVEN","TWELVE","THIRTEEN","FOURTEEN","FIFTEEN","SIXTEEN","SEVENTEEN","EIGHTEEN","NINETEEN"]
        self.NUMBER_TEN=["TEN","TWENTY","THIRTY","FORTY","FIFTY","SIXTY","SEVENTY","EIGHTY","NINETY"]
        self.NUMBER_MORE=["","THOUSAND","MILLION","BILLION"]
        self.NUMBER_SUFFIX=["k","w","","m","","","b","","","t","","","p","","","e"]
    def format(self, x): return self.format_string(str(int(x)) if float(x).is_integer() else str(x))
    def format_string(self, x):
        s=str(x).strip()
        if '.' in s:
            ip,dp=s.split('.')
            res=self._int_words(ip)
            if dp.strip('0'): res+=' POINT '+self._int_words(dp) if False else ''
            return res+' ONLY' if res else 'ZERO ONLY'
        return self._int_words(s)+' ONLY'
    def _int_words(self, s):
        # strip leading zeros
        s=s.lstrip('0') or '0'
        if s=='0': return 'ZERO'
        groups=[]
        while s: groups.append(s[-3:]); s=s[:-3]
        parts=[]
        for pos,g in enumerate(reversed(groups)):
            idx=len(groups)-1-pos
            w=self.trans_three(g)
            if idx>0 and w: parts.append(w+' '+self.NUMBER_MORE[idx])
            elif w: parts.append(w)
        return ' '.join(parts)
    def trans_two(self, s):
        n=int(s)
        if n<10: return self.NUMBER[n]
        if n<20: return self.NUMBER_TEEN[n-10]
        return self.NUMBER_TEN[n//10-1]+((' '+self.NUMBER[n%10]) if n%10 else '')
    def trans_three(self, s):
        n=int(s)
        if n==0: return ''
        if n<100: return self.trans_two(str(n).zfill(2)) if n>=10 else self.NUMBER[n]
        return self.NUMBER[n//100]+' HUNDRED AND '+self.trans_two(str(n%100).zfill(2)) if n%100>=10 else (self.NUMBER[n//100]+' HUNDRED'+((' AND '+self.NUMBER[n%100]) if n%100 else ''))
    def parse_more(self, i): return self.NUMBER_MORE[i]
