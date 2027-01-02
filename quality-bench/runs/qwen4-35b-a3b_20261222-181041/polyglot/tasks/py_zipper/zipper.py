class _Node:
    __slots__ = ("value", "left", "right", "arity")

    def __init__(self, value, left=None, right=None, arity=3):
        self.value = value
        self.left = left
        self.right = right
        self.arity = arity


def _clone(node):
    if node is None:
        return None
    return _Node(node.value, _clone(node.left), _clone(node.right), node.arity)


def _parse(tree):
    """Return (node, fmt) where fmt describes the input representation."""
    if tree is None:
        return None, "none"
    if isinstance(tree, dict):
        return _Node(tree.get("value"),
                      _parse(tree.get("left"))[0],
                      _parse(tree.get("right"))[0]), "dict"
    if isinstance(tree, (tuple, list)):
        value = tree[0]
        left = _parse(tree[1])[0] if len(tree) > 1 else None
        right = _parse(tree[2])[0] if len(tree) > 2 else None
        return _Node(value, left, right, len(tree)), "tuple"
    if hasattr(tree, "value") and hasattr(tree, "left") and hasattr(tree, "right"):
        return _Node(tree.value, _parse(tree.left)[0], _parse(tree.right)[0]), \
            ("object", type(tree))
    raise ValueError("unknown tree format")


def _unparse(node, fmt):
    if node is None:
        return None
    left = _unparse(node.left, fmt)
    right = _unparse(node.right, fmt)
    if fmt == "dict":
        return {"value": node.value, "left": left, "right": right}
    if fmt == "tuple":
        if node.arity == 1:
            return (node.value,)
        if node.arity == 2:
            return (node.value, left)
        return (node.value, left, right)
    if isinstance(fmt, tuple) and fmt[0] == "object":
        cls = fmt[1]
        return cls(node.value, left, right)
    return (node.value, left, right)


class Zipper:
    def __init__(self, root, fmt, sides=(), focus=None):
        self._root = root
        self._fmt = fmt
        self._sides = tuple(sides)
        self._focus = focus if focus is not None else root

    @staticmethod
    def from_tree(tree):
        node, fmt = _parse(tree)
        return Zipper(node, fmt, (), node)

    def _navigate(self, sides):
        node = self._root
        for side in sides:
            node = node.left if side == "left" else node.right
        return node

    def value(self):
        return self._focus.value

    def _with_focus(self, focus):
        if not self._sides:
            return Zipper(self._root, self._fmt, (), focus)
        root = _clone(self._root)
        cur = root
        for side in self._sides[:-1]:
            cur = cur.left if side == "left" else cur.right
        if self._sides[-1] == "left":
            cur.left = focus
        else:
            cur.right = focus
        return Zipper(root, self._fmt, self._sides, focus)

    def set_value(self, value):
        focus = _Node(value, _clone(self._focus.left), _clone(self._focus.right))
        return self._with_focus(focus)

    def left(self):
        if self._focus.left is None:
            return None
        return Zipper(self._root, self._fmt, self._sides + ("left",), self._focus.left)

    def right(self):
        if self._focus.right is None:
            return None
        return Zipper(self._root, self._fmt, self._sides + ("right",), self._focus.right)

    def up(self):
        if not self._sides:
            return None
        parent = self._navigate(self._sides[:-1])
        return Zipper(self._root, self._fmt, self._sides[:-1], parent)

    def set_left(self, subtree):
        node = self._coerce(subtree)
        focus = _Node(self._focus.value, node, _clone(self._focus.right))
        return self._with_focus(focus)

    def set_right(self, subtree):
        node = self._coerce(subtree)
        focus = _Node(self._focus.value, _clone(self._focus.left), node)
        return self._with_focus(focus)

    def _coerce(self, subtree):
        if subtree is None:
            return None
        if isinstance(subtree, Zipper):
            return _clone(subtree._focus)
        if isinstance(subtree, _Node):
            return _clone(subtree)
        node, _ = _parse(subtree)
        return node

    def to_tree(self):
        return _unparse(self._focus, self._fmt)