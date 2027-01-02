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


class _Parser:
    def __init__(self, text):
        self.text = text
        self.pos = 0

    def error(self, message):
        raise ValueError(message)

    def parse(self):
        if not self.text:
            self.error("tree missing")
        tree = self.parse_tree()
        if self.pos != len(self.text):
            self.error("tree missing")
        return tree

    def parse_tree(self):
        if self.pos >= len(self.text) or self.text[self.pos] != "(":
            self.error("tree missing")
        self.pos += 1
        if self.pos >= len(self.text) or self.text[self.pos] != ";":
            self.error("tree with no nodes")
        root = self.parse_node()
        current = root
        while self.pos < len(self.text):
            char = self.text[self.pos]
            if char == ";":
                child = self.parse_node()
                current.children.append(child)
                current = child
            elif char == "(":
                current.children.append(self.parse_tree())
            elif char == ")":
                self.pos += 1
                return root
            else:
                self.error("properties without delimiter")
        self.error("properties without delimiter")

    def parse_node(self):
        self.pos += 1
        properties = {}
        count = 0
        while self.pos < len(self.text) and self.text[self.pos] not in ";()":
            key = self.parse_property()
            if key in properties:
                self.error("properties without delimiter")
            properties[key] = self.parse_values()
            count += 1
        if count == 0:
            self.error("tree with no nodes")
        return SgfTree(properties)

    def parse_property(self):
        start = self.pos
        while self.pos < len(self.text) and "A" <= self.text[self.pos] <= "Z":
            self.pos += 1
        if self.pos == start:
            if self.pos < len(self.text) and self.text[self.pos].isalpha():
                self.error("property must be in uppercase")
            self.error("properties without delimiter")
        if self.pos >= len(self.text) or self.text[self.pos] != "[":
            self.error("properties without delimiter")
        return self.text[start:self.pos]

    def parse_values(self):
        values = []
        while self.pos < len(self.text) and self.text[self.pos] == "[":
            values.append(self.parse_value())
        if not values:
            self.error("properties without delimiter")
        return values[0] if len(values) == 1 else values

    def parse_value(self):
        self.pos += 1
        result = []
        while self.pos < len(self.text):
            char = self.text[self.pos]
            if char == "]":
                self.pos += 1
                return "".join(result)
            if char == "\\":
                self.pos += 1
                if self.pos >= len(self.text):
                    self.error("properties without delimiter")
                escaped = self.text[self.pos]
                if escaped == "\n":
                    pass
                elif escaped.isspace():
                    result.append(" ")
                else:
                    result.append(escaped)
                self.pos += 1
            elif char == "\n":
                result.append(char)
                self.pos += 1
            elif char.isspace():
                result.append(" ")
                self.pos += 1
            else:
                result.append(char)
                self.pos += 1
        self.error("properties without delimiter")


def parse(input_string):
    return _Parser(input_string).parse()
