from json import dumps


class Tree:
    def __init__(self, label, children=None):
        self.label = label
        self.children = children if children is not None else []

    def __dict__(self):
        return {self.label: [c.__dict__() for c in sorted(self.children)]}

    def __str__(self, indent=None):
        return dumps(self.__dict__(), indent=indent)

    def __lt__(self, other):
        return self.label < other.label

    def __eq__(self, other):
        return self.__dict__() == other.__dict__()

    def copy(self):
        return Tree(self.label, [child.copy() for child in self.children])

    def find(self, label):
        if self.label == label:
            return self
        for child in self.children:
            found = child.find(label)
            if found is not None:
                return found
        return None

    def path_to_node(self, label):
        """List of Tree nodes from this root down to the node with `label`."""
        if self.label == label:
            return [self]
        for child in self.children:
            path = child.path_to_node(label)
            if path is not None:
                return [self] + path
        return None

    def from_pov(self, from_node):
        tree = self.copy()
        path = tree.path_to_node(from_node)
        if path is None:
            raise ValueError("tree is missing")
        for index in range(len(path) - 1, 0, -1):
            child = path[index]
            parent = path[index - 1]
            parent.children = [c for c in parent.children if c is not child]
            child.children.append(parent)
        return path[-1]

    def path_to(self, from_node, to_node):
        if self.find(from_node) is None:
            raise ValueError("starting node is missing")
        root = self.from_pov(from_node)
        path = root.path_to_node(to_node)
        if path is None:
            raise ValueError("end node is missing")
        return [node.label for node in path]
