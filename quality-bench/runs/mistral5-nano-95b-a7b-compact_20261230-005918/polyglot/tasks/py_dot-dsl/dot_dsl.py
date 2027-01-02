NODE, EDGE, ATTR = range(3)


class Node:
    def __init__(self, name, attrs):
        if not isinstance(name, str) or not name or not isinstance(attrs, dict):
            raise ValueError("NODE malformed")
        self.name = name
        self.attrs = attrs

    def __eq__(self, other):
        return isinstance(other, Node) and self.name == other.name and self.attrs == other.attrs

    def __hash__(self):
        return hash((self.name, tuple(sorted(self.attrs.items()))))


class Edge:
    def __init__(self, src, dst, attrs):
        if (not isinstance(src, str) or not src or not isinstance(dst, str)
                or not dst or not isinstance(attrs, dict)):
            raise ValueError("EDGE malformed")
        self.src = src
        self.dst = dst
        self.attrs = attrs

    def __eq__(self, other):
        return (isinstance(other, Edge) and self.src == other.src
                and self.dst == other.dst and self.attrs == other.attrs)

    def __hash__(self):
        return hash((self.src, self.dst, tuple(sorted(self.attrs.items()))))


class Graph:
    def __init__(self, data=None):
        if data is not None and not isinstance(data, list):
            raise TypeError("Graph data malformed")
        self.nodes = set()
        self.edges = set()
        self.attrs = {}
        if data is None:
            return
        for item in data:
            if not isinstance(item, tuple):
                raise TypeError("Graph data malformed")
            kind = item[0] if item else None
            if kind == NODE:
                if len(item) != 3:
                    raise TypeError("Graph data malformed")
                self.nodes.add(Node(item[1], item[2]))
            elif kind == EDGE:
                if len(item) != 4:
                    raise TypeError("Graph data malformed")
                self.edges.add(Edge(item[1], item[2], item[3]))
            elif kind == ATTR:
                if len(item) != 3 or not isinstance(item[1], str):
                    raise ValueError("ATTR malformed")
                self.attrs[item[1]] = item[2]
            else:
                raise TypeError("Graph data malformed")
