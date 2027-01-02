import java.util.*;
class Tree {
    private final String label;
    private final List<Tree> children;
    public Tree(String label) { this(label, new ArrayList<>()); }
    public Tree(String label, List<Tree> children) { this.label = label; this.children = children; }
    public static Tree of(String label) { return new Tree(label); }
    public static Tree of(String label, List<Tree> children) { return new Tree(label, children); }
    @Override public boolean equals(Object o) { if (this == o) return true; if (o == null || getClass() != o.getClass()) return false; Tree tree = (Tree) o; return label.equals(tree.label) && children.size() == tree.children.size() && children.containsAll(tree.children) && tree.children.containsAll(children); }
    @Override public int hashCode() { return Objects.hash(label, children); }
    @Override public String toString() { return "Tree{" + label + ", " + children + "}"; }
    private Tree find(String target){ if(label.equals(target)) return this; for(Tree c:children){ Tree r=c.find(target); if(r!=null) return r; } return null; }
    private List<Tree> path(String target){ if(label.equals(target)) return List.of(this); for(Tree c:children){ List<Tree> p=c.path(target); if(p!=null) return new ArrayList<>(List.of(this).addAll(p)==null?List.of(this):List.of(this)); } return null; }
    // Simpler path using recursion returning list
    private List<Tree> findPath(String target, List<Tree> acc){ acc.add(this); if(label.equals(target)) return acc; for(Tree c:children){ List<Tree> r=c.findPath(target, new ArrayList<>(acc)); if(r!=null) return r; } return null; }
    public Tree fromPov(String fromNode) {
        List<Tree> p=findPath(fromNode, new ArrayList<>());
        if(p==null) throw new IllegalArgumentException("not found");
        Tree node=p.get(p.size()-1);
        List<Tree> kids=new ArrayList<>();
        for(Tree c: node.children) kids.add(deepCopy(c));
        if(p.size()>1) kids.add(parentTree(p, p.size()-2, p.get(p.size()-1)));
        return new Tree(node.label, kids);
    }
    private Tree deepCopy(Tree t){ List<Tree> ks=new ArrayList<>(); for(Tree c:t.children) ks.add(deepCopy(c)); return new Tree(t.label, ks); }
    private Tree parentTree(List<Tree> p, int idx, Tree exclude){
        Tree node=p.get(idx); List<Tree> kids=new ArrayList<>();
        for(Tree c: node.children) if(c!=exclude) kids.add(deepCopy(c));
        if(idx>0) kids.add(parentTree(p, idx-1, node));
        return new Tree(node.label, kids);
    }
    public List<String> pathTo(String fromNode, String toNode) {
        List<Tree> p1=findPath(fromNode, new ArrayList<>()); List<Tree> p2=findPath(toNode, new ArrayList<>());
        if(p1==null||p2==null) throw new IllegalArgumentException("not found");
        int i=0; while(i<p1.size()&&i<p2.size()&&p1.get(i).label.equals(p2.get(i).label)) i++;
        List<String> result=new ArrayList<>();
        for(int k=p1.size()-1;k>=i;k--) result.add(p1.get(k).label);
        if(i>0) result.add(p1.get(i-1).label);
        for(int k=i;k<p2.size();k++) result.add(p2.get(k).label);
        return result;
    }
}