import java.util.*;
class CustomSet<T> {
    private Set<T> set;
    CustomSet() { set=new HashSet<>(); }
    CustomSet(Collection<T> data) { set=new HashSet<>(data); }
    boolean isEmpty() { return set.isEmpty(); }
    boolean contains(T element) { return set.contains(element); }
    boolean isDisjoint(CustomSet<T> other) { for(T e:set) if(other.contains(e)) return false; return true; }
    boolean add(T element) { return set.add(element); }
    @Override public boolean equals(Object obj) { return obj instanceof CustomSet && ((CustomSet)obj).set.equals(set); }
    CustomSet<T> getIntersection(CustomSet<T> other) { CustomSet<T> r=new CustomSet<>(); for(T e:set) if(other.contains(e)) r.add(e); return r; }
    CustomSet<T> getUnion(CustomSet<T> other) { CustomSet<T> r=new CustomSet<>(set); for(T e:other.set) r.add(e); return r; }
    CustomSet<T> getDifference(CustomSet<T> other) { CustomSet<T> r=new CustomSet<>(); for(T e:set) if(!other.contains(e)) r.add(e); return r; }
    boolean isSubset(CustomSet<T> other) { for(T e:set) if(!other.contains(e)) return false; return true; }
}