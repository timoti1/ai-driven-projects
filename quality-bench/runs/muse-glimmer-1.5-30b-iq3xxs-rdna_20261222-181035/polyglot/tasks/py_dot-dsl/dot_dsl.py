
NODE, EDGE, ATTR = range(3)
class Node:
    def __init__(self, name, attrs):
        self.name=name; self.attrs=attrs
    def __eq__(self, other):
        return isinstance(other, Node) and self.name==other.name and self.attrs==other.attrs
    def __repr__(self): return f"Node({self.name!r}, {self.attrs!r})"
class Edge:
    def __init__(self, src, dst, attrs):
        self.src=src; self.dst=dst; self.attrs=attrs
    def __eq__(self, other):
        return isinstance(other, Edge) and self.src==other.src and self.dst==other.dst and self.attrs==other.attrs
    def __repr__(self): return f"Edge({self.src!r}, {self.dst!r}, {self.attrs!r})"
class Graph:
    def __init__(self, data=None):
        if data is None: raise TypeError("Graph data malformed")
        try: items=list(data)
        except Exception: raise TypeError("Graph data malformed")
        self.nodes=[]; self.edges=[]; self.attrs={}
        for item in items:
            try:
                if not isinstance(item, (list,tuple)) or len(item)==0: raise TypeError("Graph data malformed")
                kind=item[0]
                if kind==NODE:
                    if len(item)!=3 or not isinstance(item[1], str) or not isinstance(item[2], dict): raise ValueError("NODE malformed")
                    self.nodes.append(Node(item[1], item[2]))
                elif kind==EDGE:
                    if len(item)!=4 or not isinstance(item[1], str) or not isinstance(item[2], str) or not isinstance(item[3], dict): raise ValueError("EDGE malformed")
                    self.edges.append(Edge(item[1], item[2], item[3]))
                elif kind==ATTR:
                    if len(item)!=3 or not isinstance(item[1], str) or not isinstance(item[2], str): raise ValueError("ATTR malformed")
                    self.attrs[item[1]]=item[2]
                else: raise TypeError("Graph data malformed")
            except (TypeError, ValueError):
                raise
            except Exception as e: raise TypeError("Graph data malformed")
