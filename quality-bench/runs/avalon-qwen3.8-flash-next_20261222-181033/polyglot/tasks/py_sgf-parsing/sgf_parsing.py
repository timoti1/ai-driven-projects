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

    def __repr__(self):
        return f"SgfTree({self.properties!r}, {self.children!r})"


def _compose_value(raw):
    """Apply the SGF text-composition rules to a property value."""
    out = []
    index = 0
    length = len(raw)
    while index < length:
        char = raw[index]
        if char == "\\":
            index += 1
            if index >= length:
                break
            nxt = raw[index]
            if nxt == "\n":  # soft line break: removed entirely
                index += 1
                continue
            if nxt.isspace():
                out.append(" ")
                index += 1
                continue
            out.append(nxt)
            index += 1
            continue
        if char.isspace() and char != "\n":
            out.append(" ")
            index += 1
            continue
        out.append(char)
        index += 1
    return "".join(out)


def parse(input_string):
    if not input_string or input_string[0] != "(":
        raise ValueError("tree missing")

    text = input_string
    length = len(text)
    pos = 0
    root = None
    current = None
    saved = []

    def read_value():
        nonlocal pos
        # text[pos] == '['
        pos += 1
        raw = []
        while pos < length:
            char = text[pos]
            if char == "\\":
                raw.append(char)
                pos += 1
                if pos < length:
                    raw.append(text[pos])
                    pos += 1
                continue
            if char == "]":
                pos += 1
                return _compose_value("".join(raw))
            raw.append(char)
            pos += 1
        raise ValueError("properties without delimiter")

    while pos < length:
        char = text[pos]
        if char == "(":
            pos += 1
            if pos >= length or text[pos] != ";":
                raise ValueError("tree with no nodes")
            pos += 1
            node = SgfTree()
            if current is None:
                root = node
            else:
                current.children.append(node)
            saved.append(current)
            current = node
            continue
        if char == ")":
            pos += 1
            if not saved:
                raise ValueError("tree missing")
            current = saved.pop()
            if not saved:
                break
            continue
        if char == ";":
            pos += 1
            node = SgfTree()
            current.children.append(node)
            current = node
            continue
        if char == "[":
            raise ValueError("properties without delimiter")
        if not char.isalpha() or not char.isupper():
            raise ValueError("property must be in uppercase")

        key = char
        pos += 1
        while pos < length and text[pos].isalpha():
            if not text[pos].isupper():
                raise ValueError("property must be in uppercase")
            key += text[pos]
            pos += 1
        if pos >= length or text[pos] != "[":
            raise ValueError("properties without delimiter")
        values = []
        while pos < length and text[pos] == "[":
            values.append(read_value())
        current.properties[key] = values

    if root is None:
        raise ValueError("tree missing")
    return root
