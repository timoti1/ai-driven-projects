def _new_node(node, value, left, right):
    cls = type(node)
    try:
        return cls(value, left, right)
    except TypeError:
        fresh = cls.__new__(cls)
        fresh.value = value
        fresh.left = left
        fresh.right = right
        return fresh


def _replace(root, path, new_node):
    if not path:
        return new_node
    direction, rest = path[0], path[1:]
    if direction == "left":
        return _new_node(root, root.value, _replace(root.left, rest, new_node), root.right)
    return _new_node(root, root.value, root.left, _replace(root.right, rest, new_node))


def _at(root, path):
    node = root
    for direction in path:
        node = getattr(node, direction)
    return node


class Zipper:
    @staticmethod
    def from_tree(tree):
        return Zipper(tree, [])

    def __init__(self, root, path=None):
        self._root = root
        self._path = list(path or [])

    def _focus(self):
        return _at(self._root, self._path)

    def _with_focus(self, new_node):
        return Zipper(_replace(self._root, self._path, new_node), self._path)

    def value(self):
        return self._focus().value

    def set_value(self, value):
        node = self._focus()
        return self._with_focus(_new_node(node, value, node.left, node.right))

    def left(self):
        node = self._focus()
        if node.left is None:
            return None
        return Zipper(self._root, self._path + ["left"])

    def set_left(self, tree):
        node = self._focus()
        return self._with_focus(_new_node(node, node.value, tree, node.right))

    def right(self):
        node = self._focus()
        if node.right is None:
            return None
        return Zipper(self._root, self._path + ["right"])

    def set_right(self, tree):
        node = self._focus()
        return self._with_focus(_new_node(node, node.value, node.left, tree))

    def up(self):
        if not self._path:
            return None
        return Zipper(self._root, self._path[:-1])

    def to_tree(self):
        return self._root

    def __eq__(self, other):
        return isinstance(other, Zipper) and (
            self._root == other._root and self._path == other._path
        )
