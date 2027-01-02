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

    def _find(self, label):
        if self.label == label:
            return self
        for child in self.children:
            found = child._find(label)
            if found is not None:
                return found
        return None

    def _path(self, label, trail=None):
        trail = (trail or []) + [self]
        if self.label == label:
            return trail
        for child in self.children:
            found = child._path(label, trail)
            if found is not None:
                return found
        return None

    def from_pov(self, from_node):
        label = from_node.label if isinstance(from_node, Tree) else from_node
        trail = self._path(label)
        if trail is None:
            raise ValueError(f"Tree doesn't contain {label}")
        node = trail[-1]

        def rebuild(n, exclude=None):
            kids = [rebuild(c) for c in n.children if c is not exclude]
            return Tree(n.label, kids)

        children = [rebuild(c) for c in node.children]
        prev = node
        for anc in reversed(trail[:-1]):
            children.append(rebuild(anc, exclude=prev))
            prev = anc
        return Tree(node.label, children)

    def path_to(self, from_node, to_node):
        start = from_node.label if isinstance(from_node, Tree) else from_node
        end = to_node.label if isinstance(to_node, Tree) else to_node
        if self._find(start) is None:
            raise ValueError(f"Tree doesn't contain {start}")
        trail = self._path(end)
        if trail is None:
            raise ValueError(f"Path from {start} to {end} doesn't exist")
        labels_s = [n.label for n in self._path(start)]
        labels_e = [n.label for n in trail]
        i = 0
        while i < min(len(labels_s), len(labels_e)) and labels_s[i] == labels_e[i]:
            i += 1
        if i == len(labels_s):
            path = [labels_s[i - 1]] + labels_e[i:]
        else:
            path = labels_s[::-1][:len(labels_s) - i + 1] + labels_e[i:]
        return path