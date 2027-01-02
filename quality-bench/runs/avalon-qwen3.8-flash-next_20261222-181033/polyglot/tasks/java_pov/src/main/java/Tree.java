import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

class Tree {
    private final String label;
    private final List<Tree> children;

    public Tree(String label) {
        this(label, new ArrayList<>());
    }

    public Tree(String label, List<Tree> children) {
        this.label = label;
        this.children = children;
    }

    public static Tree of(String label) {
        return new Tree(label);
    }

    public static Tree of(String label, List<Tree> children) {
        return new Tree(label, children);
    }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Tree tree = (Tree) o;
        return label.equals(tree.label)
                && children.size() == tree.children.size()
                && children.containsAll(tree.children)
                && tree.children.containsAll(children);
    }

    @Override
    public int hashCode() {
        return java.util.Objects.hash(label, children);
    }

    @Override
    public String toString() {
        return "Tree{" + label +
                ", " + children +
                "}";
    }

    public Tree fromPov(String fromNode) {
        Map<String, List<String>> graph = adjacency();
        if (!graph.containsKey(fromNode)) {
            throw new UnsupportedOperationException("Tree could not be reoriented");
        }
        Map<String, String> parent = breadthFirst(graph, fromNode);
        Map<String, List<String>> childrenOf = new HashMap<>();
        for (String node : graph.keySet()) {
            childrenOf.put(node, new ArrayList<>());
        }
        for (Map.Entry<String, String> entry : parent.entrySet()) {
            String node = entry.getKey();
            String ancestor = entry.getValue();
            if (ancestor != null) {
                childrenOf.get(ancestor).add(node);
            }
        }
        return build(fromNode, childrenOf);
    }

    public List<String> pathTo(String fromNode, String toNode) {
        Map<String, List<String>> graph = adjacency();
        if (!graph.containsKey(fromNode) || !graph.containsKey(toNode)) {
            throw new UnsupportedOperationException("No path found");
        }
        Map<String, String> parent = breadthFirst(graph, fromNode);
        if (!parent.containsKey(toNode)) {
            throw new UnsupportedOperationException("No path found");
        }
        List<String> path = new ArrayList<>();
        String current = toNode;
        while (current != null) {
            path.add(0, current);
            current = parent.get(current);
        }
        return path;
    }

    private Map<String, String> breadthFirst(Map<String, List<String>> graph, String start) {
        Map<String, String> parent = new HashMap<>();
        parent.put(start, null);
        Deque<String> queue = new ArrayDeque<>();
        queue.add(start);
        while (!queue.isEmpty()) {
            String node = queue.poll();
            for (String neighbour : graph.getOrDefault(node, new ArrayList<>())) {
                if (!parent.containsKey(neighbour)) {
                    parent.put(neighbour, node);
                    queue.add(neighbour);
                }
            }
        }
        return parent;
    }

    private Map<String, List<String>> adjacency() {
        Map<String, List<String>> graph = new HashMap<>();
        Deque<Tree> queue = new ArrayDeque<>();
        queue.add(this);
        while (!queue.isEmpty()) {
            Tree node = queue.poll();
            List<String> neighbours = graph.computeIfAbsent(node.label, key -> new ArrayList<>());
            for (Tree child : node.children) {
                List<String> childNeighbours =
                    graph.computeIfAbsent(child.label, key -> new ArrayList<>());
                if (!neighbours.contains(child.label)) {
                    neighbours.add(child.label);
                }
                if (!childNeighbours.contains(node.label)) {
                    childNeighbours.add(node.label);
                }
                queue.add(child);
            }
        }
        return graph;
    }

    private Tree build(String label, Map<String, List<String>> childrenOf) {
        List<Tree> children = new ArrayList<>();
        for (String child : childrenOf.getOrDefault(label, new ArrayList<>())) {
            children.add(build(child, childrenOf));
        }
        return new Tree(label, children);
    }
}
