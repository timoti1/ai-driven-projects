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

    public Tree fromPov(String fromNode) {
        // build adjacency
        Map<String, List<String>> adj=new HashMap<>();
        Deque<Tree> q=new ArrayDeque<>(); q.add(this);
        while(!q.isEmpty()){ Tree n=q.poll(); adj.putIfAbsent(n.label, new ArrayList<>()); for(Tree c: n.children){ adj.get(n.label).add(c.label); adj.putIfAbsent(c.label, new ArrayList<>()); adj.get(c.label).add(n.label); q.add(c);} }
        if(!adj.containsKey(fromNode)) throw new IllegalArgumentException("Node not found");
        Set<String> visited=new HashSet<>(); visited.add(fromNode);
        Deque<String> stack=new ArrayDeque<>(); stack.add(fromNode);
        // Build recursively
        java.util.function.Function<String, Tree> build=new java.util.function.Function<String, Tree>() {
            public Tree apply(String label){
                List<Tree> kids=new ArrayList<>();
                for(String nb: adj.get(label)) if(!visited.contains(nb)){ visited.add(nb); kids.add(apply(nb)); }
                return new Tree(label, kids);
            }
        };
        return build.apply(fromNode);
    }

    public List<String> pathTo(String fromNode, String toNode) {
        Map<String, List<String>> adj=new HashMap<>();
        Deque<Tree> q=new ArrayDeque<>(); q.add(this);
        while(!q.isEmpty()){ Tree n=q.poll(); adj.putIfAbsent(n.label, new ArrayList<>()); for(Tree c: n.children){ adj.get(n.label).add(c.label); adj.putIfAbsent(c.label, new ArrayList<>()); adj.get(c.label).add(n.label); q.add(c);} }
        Map<String,String> parent=new HashMap<>(); Deque<String> dq=new ArrayDeque<>(); dq.add(fromNode); parent.put(fromNode,null);
        while(!dq.isEmpty()){ String cur=dq.poll(); if(cur.equals(toNode)) break; for(String nb: adj.getOrDefault(cur,List.of())) if(!parent.containsKey(nb)){ parent.put(nb,cur); dq.add(nb);} }
        if(!parent.containsKey(toNode)) throw new IllegalArgumentException("No path found");
        List<String> path=new ArrayList<>(); String cur=toNode; while(cur!=null){ path.add(0,cur); cur=parent.get(cur); }
        return path;
    }
}
