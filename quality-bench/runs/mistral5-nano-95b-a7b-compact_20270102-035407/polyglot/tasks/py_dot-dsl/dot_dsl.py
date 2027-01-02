NODE, EDGE, ATTR = range(3)


def _valid_attrs(attrs):
    return (isinstance(attrs, dict)
            and all(isinstance(key, str) and isinstance(value, str)
                    for key, value in attrs.items()))


class Node:
    def __init__(self, name, attrs):
        if not isinstance(name, str) or not _valid_attrs(attrs):
            raise ValueError("NODE malformed")
        self.name = name
        self.attrs = attrs

    def __eq__(self, other):
        return isinstance(other, Node) and self.name == other.name and self.attrs == other.attrs


class Edge:
    def __init__(self, src, dst, attrs):
        if (not isinstance(src, str) or not isinstance(dst, str)
                or not _valid_attrs(attrs)):
            raise ValueError("EDGE malformed")
        self.src = src
        self.dst = dst
        self.attrs = attrs

    def __eq__(self, other):
        return (isinstance(other, Edge) and self.src == other.src
                and self.dst == other.dst and self.attrs == other.attrs)


class Graph:
    def __init__(self, data=None):
        if data is None:
            self.data = []
            return
        if not isinstance(data, list):
            raise TypeError("Graph data malformed")

        parsed = []
        for item in data:
            if not isinstance(item, tuple) or not item:
                raise TypeError("Graph data malformed")
            kind = item[0]
            try:
                if kind == NODE and len(item) == 3:
                    parsed.append(Node(item[1], item[2]))
                elif kind == EDGE and len(item) == 4:
                    parsed.append(Edge(item[1], item[2], item[3]))
                elif kind == ATTR and len(item) == 3:
                    # Graph attributes are represented by a Node-like record.
                    if not isinstance(item[1], str) or not isinstance(item[2], str):
                        raise ValueError("ATTR malformed")
                    parsed.append(item)
                else:
                    raise TypeError("Graph data malformed")
            except ValueError:
                raise
        self.data = parsed
