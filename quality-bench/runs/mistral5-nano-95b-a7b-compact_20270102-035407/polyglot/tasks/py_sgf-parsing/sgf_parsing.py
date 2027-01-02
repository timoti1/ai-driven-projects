class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        if self.properties != other.properties:
            return False
        return len(self.children) == len(other.children) and all(
            child == other_child for child, other_child in zip(self.children, other.children))

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")
    text = input_string
    position = 0

    def skip_space():
        nonlocal position
        while position < len(text) and text[position].isspace():
            position += 1

    def decode_value(raw):
        result = []
        i = 0
        while i < len(raw):
            char = raw[i]
            if char == "\\":
                if i + 1 >= len(raw):
                    raise ValueError("properties without delimiter")
                following = raw[i + 1]
                if following == "\n":
                    i += 2
                    continue
                if following.isspace():
                    result.append(" " if following != "\n" else "\n")
                else:
                    result.append(following)
                i += 2
            elif char == "\n":
                result.append(char)
                i += 1
            elif char.isspace():
                result.append(" ")
                i += 1
            else:
                result.append(char)
                i += 1
        return "".join(result)

    def parse_value():
        nonlocal position
        if position >= len(text) or text[position] != "[":
            raise ValueError("properties without delimiter")
        position += 1
        start = position
        escaped = False
        while position < len(text):
            char = text[position]
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == "]":
                raw = text[start:position]
                position += 1
                return decode_value(raw)
            position += 1
        raise ValueError("properties without delimiter")

    def parse_node():
        nonlocal position
        if position >= len(text) or text[position] != ";":
            raise ValueError("tree missing")
        position += 1
        properties = {}
        count = 0
        while position < len(text) and text[position] not in ";()":
            start = position
            while position < len(text) and "A" <= text[position] <= "Z":
                position += 1
            if start == position:
                raise ValueError("property must be in uppercase")
            key = text[start:position]
            values = []
            while position < len(text) and text[position] == "[":
                values.append(parse_value())
            if not values:
                raise ValueError("properties without delimiter")
            if key in properties:
                raise ValueError("properties without delimiter")
            properties[key] = values[0] if len(values) == 1 else values
            count += 1
        if count == 0:
            raise ValueError("tree with no nodes")
        return SgfTree(properties)

    def parse_tree():
        nonlocal position
        skip_space()
        if position >= len(text) or text[position] != "(":
            raise ValueError("tree missing")
        position += 1
        root = None
        current = None
        while True:
            skip_space()
            if position >= len(text):
                raise ValueError("properties without delimiter")
            char = text[position]
            if char == ")":
                position += 1
                break
            if char == ";":
                node = parse_node()
                if root is None:
                    root = node
                else:
                    current.children.append(node)
                current = node
            elif char == "(":
                if root is None:
                    raise ValueError("tree with no nodes")
                current.children.append(parse_tree())
            else:
                raise ValueError("properties without delimiter")
        if root is None:
            raise ValueError("tree with no nodes")
        return root

    result = parse_tree()
    skip_space()
    if position != len(text):
        raise ValueError("tree missing")
    return result
