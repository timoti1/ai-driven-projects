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

    def _adjacency(self):
        adjacency = {}
        labels = set()

        def visit(node, parent=None):
            if node.label in labels:
                raise ValueError("duplicate node label")
            labels.add(node.label)
            adjacency[node.label] = []
            if parent is not None:
                adjacency[node.label].append(parent.label)
                adjacency[parent.label].append(node.label)
            for child in node.children:
                visit(child, node)

        visit(self)
        return adjacency

    def from_pov(self, from_node):
        adjacency = self._adjacency()
        if from_node not in adjacency:
            raise ValueError("node not found")

        def build(label, parent=None):
            children = [build(neighbor, label) for neighbor in adjacency[label]
                        if neighbor != parent]
            return Tree(label, children)

        return build(from_node)

    def path_to(self, from_node, to_node):
        adjacency = self._adjacency()
        if from_node not in adjacency or to_node not in adjacency:
            raise ValueError("node not found")
        queue = [(from_node, [from_node])]
        seen = {from_node}
        while queue:
            node, path = queue.pop(0)
            if node == to_node:
                return path
            for neighbor in adjacency[node]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        raise ValueError("no path between nodes")
