class Zipper:
    def __init__(self, root, node=None, path=None):
        self.root = root
        self.node = root if node is None else node
        self.path = [] if path is None else path

    @staticmethod
    def from_tree(tree):
        return Zipper(tree)

    @staticmethod
    def _get(node, key, default=None):
        if isinstance(node, dict):
            return node.get(key, default)
        if isinstance(node, (list, tuple)):
            indexes = {"value": 0, "left": 1, "right": 2}
            if key in indexes and len(node) > indexes[key]:
                return node[indexes[key]]
            return default
        value = getattr(node, key, default)
        if callable(value):
            value = value()
        return value

    @staticmethod
    def _set(node, key, value):
        if isinstance(node, dict):
            node[key] = value
        elif isinstance(node, list):
            indexes = {"value": 0, "left": 1, "right": 2}
            node[indexes[key]] = value
        else:
            setattr(node, key, value)

    def value(self):
        return self._get(self.node, "value")

    def set_value(self, value):
        self._set(self.node, "value", value)
        return self

    def _move(self, side):
        child = self._get(self.node, side)
        if child is None:
            return None
        return Zipper(self.root, child, self.path + [(self.node, side)])

    def left(self):
        return self._move("left")

    def set_left(self, tree):
        self._set(self.node, "left", tree)
        return self

    def right(self):
        return self._move("right")

    def set_right(self, tree):
        self._set(self.node, "right", tree)
        return self

    def up(self):
        if not self.path:
            return None
        parent, _ = self.path[-1]
        return Zipper(self.root, parent, self.path[:-1])

    def to_tree(self):
        return self.root
