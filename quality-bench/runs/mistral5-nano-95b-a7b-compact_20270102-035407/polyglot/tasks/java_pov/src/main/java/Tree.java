import java.util.*;

class Tree {
    private final String label;
    private final List<Tree> children;

    public Tree(String label) { this(label, new ArrayList<>()); }
    public Tree(String label, List<Tree> children) { this.label = label; this.children = children; }
    public static Tree of(String label) { return new Tree(label); }
    public static Tree of(String label, List<Tree> children) { return new Tree(label, children); }

    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Tree tree = (Tree) o;
        return label.equals(tree.label) && children.equals(tree.children);
    }
    @Override public int hashCode() { return Objects.hash(label, children); }
    @Override public String toString() { return "Tree{" + label + ", " + children + "}"; }

    private void collect(Map<String, Tree> nodes, Map<Tree, List<Tree>> adjacency) {
        nodes.put(label, this);
        List<Tree> links = new ArrayList<>(children);
        for (Tree child : children) { links.add(child); child.collect(nodes, adjacency); }
        // The parent link is added by the caller after the child has been collected.
        adjacency.put(this, links);
    }

    private Map<Tree, List<Tree>> graph() {
        Map<String, Tree> nodes = new HashMap<>();
        Map<Tree, List<Tree>> adjacency = new IdentityHashMap<>();
        collect(nodes, adjacency);
        for (Tree node : nodes.values()) {
            List<Tree> links = adjacency.get(node);
            for (Tree child : node.children) {
                List<Tree> childLinks = adjacency.get(child);
                if (!childLinks.contains(node)) childLinks.add(node);
            }
        }
        return adjacency;
    }

    public Tree fromPov(String fromNode) {
        Map<Tree, List<Tree>> graph = graph();
        Tree root = null;
        for (Tree node : graph.keySet()) if (node.label.equals(fromNode)) { root = node; break; }
        if (root == null) throw new UnsupportedOperationException("Tree could not be reoriented");
        return reorient(root, null, graph);
    }

    private Tree reorient(Tree node, Tree parent, Map<Tree, List<Tree>> graph) {
        List<Tree> result = new ArrayList<>();
        for (Tree next : graph.get(node)) if (next != parent) result.add(reorient(next, node, graph));
        return new Tree(node.label, result);
    }

    public List<String> pathTo(String fromNode, String toNode) {
        Map<Tree, List<Tree>> graph = graph();
        Tree start = null, end = null;
        for (Tree node : graph.keySet()) {
            if (node.label.equals(fromNode)) start = node;
            if (node.label.equals(toNode)) end = node;
        }
        if (start == null || end == null) throw new UnsupportedOperationException("No path found");
        Deque<Tree> queue = new ArrayDeque<>();
        Map<Tree, Tree> parent = new IdentityHashMap<>();
        queue.add(start); parent.put(start, null);
        while (!queue.isEmpty()) {
            Tree current = queue.remove();
            if (current == end) break;
            for (Tree next : graph.get(current)) if (!parent.containsKey(next)) { parent.put(next, current); queue.add(next); }
        }
        if (!parent.containsKey(end)) throw new UnsupportedOperationException("No path found");
        LinkedList<String> path = new LinkedList<>();
        for (Tree current = end; current != null; current = parent.get(current)) path.addFirst(current.label);
        return path;
    }
}
