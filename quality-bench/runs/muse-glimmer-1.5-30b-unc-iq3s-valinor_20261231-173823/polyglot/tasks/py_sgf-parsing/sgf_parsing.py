class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}; self.children = children or []
    def __eq__(self, other):
        if not isinstance(other, SgfTree): return False
        return self.properties==other.properties and self.children==other.children
    def __ne__(self, other): return not self==other
def parse(input_string):
    s=input_string; idx=[0]
    def parse_tree():
        # '(' node children... ')'
        if s[idx[0]]!='(': raise ValueError("expected (")
        idx[0]+=1
        props={}
        while idx[0]<len(s) and s[idx[0]]!='(' and s[idx[0]]!=')':
            # key: uppercase letters
            key=""
            while idx[0]<len(s) and s[idx[0]].isupper():
                key+=s[idx[0]]; idx[0]+=1
            vals=[]
            while idx[0]<len(s) and s[idx[0]]=='[':
                idx[0]+=1; val=""
                while idx[0]<len(s) and s[idx[0]]!=']':
                    if s[idx[0]]=='\\':
                        idx[0]+=1
                        if idx[0]<len(s):
                            if s[idx[0]]=='\n': pass
                            elif s[idx[0]].isspace(): val+=' '
                            else: val+=s[idx[0]]
                            idx[0]+=1
                    else:
                        ch=s[idx[0]]
                        val+= ' ' if ch.isspace() and ch!='\n' else ch
                        idx[0]+=1
                idx[0]+=1  # ]
                vals.append(val)
            props[key]=vals
        children=[]
        while idx[0]<len(s) and s[idx[0]]=='(':
            children.append(parse_tree())
        if idx[0]>=len(s) or s[idx[0]]!=')': raise ValueError("expected )")
        idx[0]+=1
        return SgfTree(props, children)
    return parse_tree()
