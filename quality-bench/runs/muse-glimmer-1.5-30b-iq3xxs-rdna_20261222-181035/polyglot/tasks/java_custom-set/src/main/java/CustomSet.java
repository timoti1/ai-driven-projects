
import java.util.Collection; import java.util.HashSet; import java.util.Set;
class CustomSet<T> {
    private final Set<T> data;
    CustomSet() { data=new HashSet<>(); }
    CustomSet(Collection<T> d) { data=new HashSet<>(d); }
    boolean isEmpty(){ return data.isEmpty(); }
    boolean contains(T e){ return data.contains(e); }
    boolean isDisjoint(CustomSet<T> o){ for(T e:data) if(o.contains(e)) return false; return true; }
    boolean add(T e){ return data.add(e); }
    public boolean equals(Object o){ return o instanceof CustomSet && data.equals(((CustomSet)o).data); }
    CustomSet<T> getIntersection(CustomSet<T> o){ Set<T> r=new HashSet<>(); for(T e:data) if(o.contains(e)) r.add(e); return new CustomSet<>(r); }
    CustomSet<T> getUnion(CustomSet<T> o){ Set<T> r=new HashSet<>(data); r.addAll(o.data); return new CustomSet<>(r); }
    CustomSet<T> getDifference(CustomSet<T> o){ Set<T> r=new HashSet<>(); for(T e:data) if(!o.contains(e)) r.add(e); return new CustomSet<>(r); }
    boolean isSubset(CustomSet<T> o){ return o.data.containsAll(data); }
}
