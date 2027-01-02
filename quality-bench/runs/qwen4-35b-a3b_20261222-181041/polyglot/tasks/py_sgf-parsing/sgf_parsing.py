class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        for key, value in self.properties.items():
            if key not in other.properties:
                return False
            if other.properties[key] != value:
                return False
        for key in other.properties.keys():
            if key not in self.properties:
                return False
        if len(self.children) != len(other.children):
            return False
        for child, other_child in zip(self.children, other.children):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    s = input_string
    if s is None or s.strip() == "":
        raise ValueError("tree missing")
    if s[0] != "(" or s[-1] != ")":
        raise ValueError("tree missing")

    pos = [0]

    def peek():
        return s[pos[0]] if pos[0] < len(s) else None

    def expect(ch):
        if peek() != ch:
            raise ValueError("properties without delimiter")
        pos[0] += 1

    def parse_value():
        out = []
        while True:
            ch = peek()
            if ch is None:
                raise ValueError("properties without delimiter")
            if ch == "]":
                pos[0] += 1
                return "".join(out)
            if ch == "\\":
                pos[0] += 1
                nxt = peek()
                if nxt is None:
                    raise ValueError("properties without delimiter")
                if nxt == "\n":
                    pos[0] += 1  # newline removed
                elif nxt in " \t":
                    out.append(" ")
                    pos[0] += 1
                else:
                    out.append(nxt)
                    pos[0] += 1
            elif ch == "\n":
                out.append("\n")
                pos[0] += 1
            elif ch in " \t":
                out.append(" ")
                pos[0] += 1
            else:
                out.append(ch)
                pos[0] += 1

    def parse_property():
        key = []
        while peek() is not None and peek().isalpha() and peek().isupper():
            key.append(peek())
            pos[0] += 1
        if not key:
            ch = peek()
            if ch is not None and ch.isalpha() and ch.islower():
                raise ValueError("property must be in uppercase")
            raise ValueError("properties without delimiter")
        values = []
        while peek() == "[":
            pos[0] += 1
            values.append(parse_value())
        if not values:
            raise ValueError("properties without delimiter")
        return "".join(key), values

    def parse_node():
        expect(";")
        properties = {}
        while peek() is not None and peek().isalpha():
            key, values = parse_property()
            properties[key] = values
        return SgfTree(properties, [])

    def parse_tree():
        expect("(")
        if peek() == ")":
            raise ValueError("tree with no nodes")
        node = parse_node()
        while peek() == ";" or peek() == "(":
            if peek() == ";":
                node.children.append(parse_node())
            else:
                node.children.append(parse_tree())
        if not node.properties and not node.children:
            raise ValueError("tree with no nodes")
        expect(")")
        return node

    tree = parse_tree()
    if pos[0] != len(s):
        raise ValueError("tree missing")
    return tree