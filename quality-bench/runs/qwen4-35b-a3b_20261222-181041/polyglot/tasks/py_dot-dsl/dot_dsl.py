NODE, EDGE, ATTR = range(3)


class Node:
    def __init__(self, name, attrs):
        self.name = name
        self.attrs = attrs

    def __eq__(self, other):
        return self.name == other.name and self.attrs == other.attrs


class Edge:
    def __init__(self, src, dst, attrs):
        self.src = src
        self.dst = dst
        self.attrs = attrs

    def __eq__(self, other):
        return (self.src == other.src and
                self.dst == other.dst and
                self.attrs == other.attrs)


def _parse_attrs(item):
    attrs = item[2] if len(item) > 2 else None
    if attrs is None:
        return {}
    if not isinstance(attrs, tuple) or attrs[0] != ATTR:
        raise ValueError("malformed attribute tuple")
    if len(attrs) != 3 or not isinstance(attrs[1], str):
        raise ValueError("malformed attribute tuple")
    return {attrs[1]: attrs[2]}


class Graph:
    def __init__(self, data=None):
        self.nodes = {}
        self.edges = []
        self.attrs = {}

        if data is None:
            return

        for item in data:
            if not isinstance(item, tuple):
                raise TypeError("malformed graph tuple")
            if item[0] == ATTR:
                if len(item) != 3 or not isinstance(item[1], str):
                    raise ValueError("malformed attribute tuple")
                self.attrs[item[1]] = item[2]
            elif item[0] == NODE:
                if len(item) != 3 or not isinstance(item[1], str):
                    raise ValueError("malformed node tuple")
                node = Node(item[1], _parse_attrs((None, None, item[2]) if len(item) > 2 else (None, None)))
                self.nodes[item[1]] = node
            elif item[0] == EDGE:
                if len(item) != 4 or not isinstance(item[1], str) or not isinstance(item[2], str):
                    raise ValueError("malformed edge tuple")
                edge = Edge(item[1], item[2], _parse_attrs((None, None, item[3]) if len(item) > 3 else (None, None)))
                self.edges.append(edge)
            else:
                raise TypeError("malformed graph tuple")