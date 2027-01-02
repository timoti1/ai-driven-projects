NODE, EDGE, ATTR = range(3)

_TAGS = {"NODE": NODE, "EDGE": EDGE, "ATTR": ATTR}


class Node:
    def __init__(self, name, attrs):
        self.name = name
        self.attrs = attrs

    def __eq__(self, other):
        return self.name == other.name and self.attrs == other.attrs

    def __repr__(self):
        return f"Node({self.name!r}, {self.attrs!r})"


class Edge:
    def __init__(self, src, dst, attrs):
        self.src = src
        self.dst = dst
        self.attrs = attrs

    def __eq__(self, other):
        return (
            self.src == other.src and self.dst == other.dst and self.attrs == other.attrs
        )

    def __repr__(self):
        return f"Edge({self.src!r}, {self.dst!r}, {self.attrs!r})"


class Graph:
    def __init__(self, data=None):
        self.nodes = []
        self.edges = []
        self.attrs = {}

        if data is None:
            return

        if isinstance(data, (str, bytes)):
            raise TypeError("Graph data malformed")

        for item in data:
            if not isinstance(item, (tuple, list)):
                raise TypeError("Graph data malformed")
            if len(item) < 2:
                raise TypeError("Graph data malformed")

            kind = item[0]
            if isinstance(kind, str):
                if kind.upper() not in _TAGS:
                    raise TypeError("Graph item malformed")
                kind = _TAGS[kind.upper()]
            if kind not in (NODE, EDGE, ATTR):
                raise TypeError("Graph item malformed")

            if kind == NODE:
                if len(item) != 3:
                    raise ValueError("NODE malformed")
                name, attrs = item[1], item[2]
                if not isinstance(name, str) or not isinstance(attrs, dict):
                    raise ValueError("NODE malformed")
                self.nodes.append(Node(name, attrs))
            elif kind == EDGE:
                if len(item) != 4:
                    raise ValueError("EDGE malformed")
                src, dst, attrs = item[1], item[2], item[3]
                if (
                    not isinstance(src, str)
                    or not isinstance(dst, str)
                    or not isinstance(attrs, dict)
                ):
                    raise ValueError("EDGE malformed")
                self.edges.append(Edge(src, dst, attrs))
            else:
                if len(item) != 3:
                    raise ValueError("ATTR malformed")
                key, value = item[1], item[2]
                if not isinstance(key, str) or not isinstance(value, str):
                    raise ValueError("ATTR malformed")
                self.attrs[key] = value
