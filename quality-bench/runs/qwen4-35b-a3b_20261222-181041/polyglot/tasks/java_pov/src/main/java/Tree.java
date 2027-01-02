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
        return label.equals(tree.label)
                && children.size() == tree.children.size()
                && children.containsAll(tree.children)
                && tree.children.containsAll(children);
    }

    @Override
    public int hashCode() {
        return Objects.hash(label, children);
    }

    @Override
    public String toString() {
        return "Tree{" + label +
                ", " + children +
                "}";
    }

    private boolean contains(String node) {
        if (label.equals(node)) return true;
        for (Tree child : children) {
            if (child.contains(node)) return true;
        }
        return false;
    }

    private Tree findParent(String node) {
        for (Tree child : children) {
            if (child.label.equals(node)) return this;
            Tree found = child.findParent(node);
            if (found != null) return found;
        }
        return null;
    }

    private List<String> rootPath(String node) {
        if (label.equals(node)) {
            List<String> path = new ArrayList<>();
            path.add(label);
            return path;
        }
        for (Tree child : children) {
            List<String> path = child.rootPath(node);
            if (path != null) {
                path.add(0, label);
                return path;
            }
        }
        return null;
    }

    public Tree fromPov(String fromNode) {
        if (!contains(fromNode)) {
            throw new UnsupportedOperationException("Tree could not be reoriented");
        }
        return reparent(fromNode);
    }

    private Tree reparent(String node) {
        Tree parent = findParent(node);
        if (parent == null) {
            // node is the root; rebuild with copies of children
            List<Tree> newChildren = new ArrayList<>();
            for (Tree child : children) newChildren.add(child);
            return new Tree(label, newChildren);
        }
        List<Tree> newChildren = new ArrayList<>();
        for (Tree sibling : parent.children) {
            if (sibling != findSelf(node)) newChildren.add(sibling);
        }
        newChildren.add(parent.reparent(parent.label));
        return new Tree(node, newChildren);
    }

    private Tree findSelf(String node) {
        if (label.equals(node)) return this;
        for (Tree child : children) {
            Tree found = child.findSelf(node);
            if (found != null) return found;
        }
        return null;
    }

    public List<String> pathTo(String fromNode, String toNode) {
        List<String> pFrom = rootPath(fromNode);
        List<String> pTo = rootPath(toNode);
        if (pFrom == null || pTo == null) {
            throw new UnsupportedOperationException("No path found");
        }
        int i = 0;
        while (i < pFrom.size() && i < pTo.size() && pFrom.get(i).equals(pTo.get(i))) {
            i++;
        }
        List<String> path = new ArrayList<>();
        for (int k = i - 1; k >= 0; k--) {
            path.add(pFrom.get(k));
        }
        for (int k = i; k < pTo.size(); k++) {
            path.add(pTo.get(k));
        }
        return path;
    }
}