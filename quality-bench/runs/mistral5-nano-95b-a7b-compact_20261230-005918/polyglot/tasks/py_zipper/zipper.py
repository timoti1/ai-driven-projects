class Zipper:
    def __init__(self, tree, path=()):
        self.tree = tree
        self.path = tuple(path)

    @staticmethod
    def from_tree(tree):
        if not _is_binary(tree):
            raise ValueError("invalid binary tree")
        return Zipper(tree)

    def _focus(self):
        node = self.tree
        for direction in self.path:
            node = node[1] if direction == 0 else node[2]
        return node

    def value(self):
        return self._focus()[0]

    def set_value(self, value):
        node = self._focus()
        return Zipper(_update(self.tree, self.path, (value, node[1], node[2])), self.path)

    def left(self):
        node = self._focus()
        if node[1] is None:
            return None
        return Zipper(self.tree, self.path + (0,))

    def set_left(self, tree):
        if not _is_binary(tree) and tree is not None:
            raise ValueError("invalid binary tree")
        return Zipper(_update(self.tree, self.path + (0,), tree), self.path)

    def right(self):
        node = self._focus()
        if node[2] is None:
            return None
        return Zipper(self.tree, self.path + (1,))

    def set_right(self, tree):
        if not _is_binary(tree) and tree is not None:
            raise ValueError("invalid binary tree")
        return Zipper(_update(self.tree, self.path + (1,), tree), self.path)

    def up(self):
        if not self.path:
            return None
        return Zipper(self.tree, self.path[:-1])

    def to_tree(self):
        return self.tree


def _is_binary(tree):
    return isinstance(tree, (tuple, list)) and len(tree) == 3


def _update(tree, path, replacement):
    if not path:
        return replacement
    direction = path[0]
    node = tree
    children = list(node[1:])
    children[direction] = _update(children[direction], path[1:], replacement)
    return (node[0], children[0], children[1])
