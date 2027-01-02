
class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties=properties or {}; self.children=children or []
    def __eq__(self, other):
        if not isinstance(other, SgfTree): return False
        if self.properties!=other.properties: return False
        if len(self.children)!=len(other.children): return False
        return all(c==o for c,o in zip(self.children, other.children))
    def __ne__(self, other): return not self==other
def parse(input_string):
    if not input_string or not input_string.strip(): raise ValueError("tree missing")
    s=input_string; idx=0
    def parse_tree():
        nonlocal idx
        if idx>=len(s) or s[idx]!='(': raise ValueError("tree missing")
        idx+=1
        props={}
        while idx<len(s) and s[idx] not in '()':
            if s[idx]==';': idx+=1; continue
            if s[idx]=='[' and props:
                # additional value for last key
                idx+=1; val=''
                while idx<len(s) and s[idx]!=']':
                    if s[idx]=='\\' and idx+1<len(s): idx+=1; val+=s[idx]; idx+=1
                    else: val+=s[idx]; idx+=1
                idx+=1; props[list(props)[-1]].append(val); continue
            # property: uppercase letters then [value]
            start=idx
            while idx<len(s) and s[idx].isalpha():
                idx+=1
            key=s[start:idx]
            if not key: raise ValueError("properties without delimiter")
            if key!=key.upper(): raise ValueError("property must be in uppercase")
            if idx>=len(s) or s[idx]!='[': raise ValueError("properties without delimiter")
            idx+=1
            val=""
            while idx<len(s) and s[idx]!=']':
                if s[idx]=='\\' and idx+1<len(s):
                    idx+=1; val+=s[idx]; idx+=1
                else:
                    val+=s[idx]; idx+=1
            if idx>=len(s): raise ValueError("properties without delimiter")
            idx+=1 # ]
            props.setdefault(key, []).append(val)
        children=[]
        while idx<len(s) and s[idx]=='(':
            children.append(parse_tree())
        if idx>=len(s) or s[idx]!=')': raise ValueError("tree missing")
        idx+=1
        return SgfTree(props, children)
    root=parse_tree()
    if not root.properties and not root.children: raise ValueError("tree with no nodes")
    return root
