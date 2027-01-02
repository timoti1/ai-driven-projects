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

    def _graph(self):
        graph = {}
        def visit(node, parent=None):
            graph.setdefault(node.label, set())
            if parent is not None:
                graph[node.label].add(parent.label)
                graph[parent.label].add(node.label)
            for child in node.children:
                visit(child, node)
        visit(self)
        return graph

    def from_pov(self, from_node):
        graph = self._graph()
        if from_node not in graph:
            raise ValueError("node is not present in the tree")
        def build(label, parent=None):
            children = [build(neighbor, label) for neighbor in graph[label]
                        if neighbor != parent]
            return Tree(label, children)
        return build(from_node)

    def path_to(self, from_node, to_node):
        graph = self._graph()
        if from_node not in graph or to_node not in graph:
            raise ValueError("node is not present in the tree")
        queue = [(from_node, [from_node])]
        seen = {from_node}
        for label, path in queue:
            if label == to_node:
                return path
            for neighbor in graph[label]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        raise ValueError("no path exists between the nodes")
