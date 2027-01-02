import java.util.*;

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
        return label.equals(tree.label) && childrenEqual(tree.children);
    }

    @Override
    public int hashCode() {
        int result = Objects.hash(label);
        for (final Tree child : children) result += child.hashCode();
        return result;
    }

    private boolean childrenEqual(List<Tree> otherChildren) {
        if (children.size() != otherChildren.size()) return false;
        final boolean[] used = new boolean[otherChildren.size()];
        for (final Tree child : children) {
            boolean found = false;
            for (int index = 0; index < otherChildren.size(); index++) {
                if (!used[index] && child.equals(otherChildren.get(index))) {
                    used[index] = true;
                    found = true;
                    break;
                }
            }
            if (!found) return false;
        }
        return true;
    }

    @Override
    public String toString() {
        return "Tree{" + label + ", " + children + "}";
    }

    public Tree fromPov(String fromNode) {
        final Map<String, Tree> nodes = new HashMap<>();
        final Map<String, List<String>> adjacency = new HashMap<>();
        collect(this, null, nodes, adjacency);
        if (!nodes.containsKey(fromNode)) {
            throw new UnsupportedOperationException("Tree could not be reoriented: node " + fromNode + " not found");
        }
        return build(fromNode, null, nodes, adjacency);
    }

    public List<String> pathTo(String fromNode, String toNode) {
        final Map<String, Tree> nodes = new HashMap<>();
        final Map<String, List<String>> adjacency = new HashMap<>();
        collect(this, null, nodes, adjacency);
        if (!nodes.containsKey(fromNode) || !nodes.containsKey(toNode)) {
            throw new UnsupportedOperationException("No path found between " + fromNode + " and " + toNode);
        }
        final Queue<String> queue = new ArrayDeque<>();
        final Map<String, String> previous = new HashMap<>();
        queue.add(fromNode);
        previous.put(fromNode, fromNode);
        while (!queue.isEmpty()) {
            final String current = queue.remove();
            if (current.equals(toNode)) break;
            for (final String neighbor : adjacency.get(current)) {
                if (!previous.containsKey(neighbor)) {
                    previous.put(neighbor, current);
                    queue.add(neighbor);
                }
            }
        }
        if (!previous.containsKey(toNode)) {
            throw new UnsupportedOperationException("No path found between " + fromNode + " and " + toNode);
        }
        final List<String> path = new ArrayList<>();
        String current = toNode;
        while (true) {
            path.add(0, current);
            if (current.equals(fromNode)) break;
            current = previous.get(current);
        }
        return path;
    }

    private void collect(Tree node, String parent, Map<String, Tree> nodes, Map<String, List<String>> adjacency) {
        if (nodes.containsKey(node.label)) {
            throw new UnsupportedOperationException("Tree contains duplicate node labels");
        }
        nodes.put(node.label, node);
        final List<String> neighbors = new ArrayList<>();
        if (parent != null) neighbors.add(parent);
        for (final Tree child : node.children) neighbors.add(child.label);
        adjacency.put(node.label, neighbors);
        for (final Tree child : node.children) collect(child, node.label, nodes, adjacency);
    }

    private Tree build(String current, String parent, Map<String, Tree> nodes, Map<String, List<String>> adjacency) {
        final List<Tree> resultChildren = new ArrayList<>();
        for (final String neighbor : adjacency.get(current)) {
            if (!neighbor.equals(parent)) resultChildren.add(build(neighbor, current, nodes, adjacency));
        }
        return new Tree(current, resultChildren);
    }
}
