import java.util.Collection;
import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

class CustomSet<T> {
    private final Set<T> data;
    CustomSet() { data = new HashSet<>(); }
    CustomSet(Collection<T> data) { this.data = new HashSet<>(data); }
    boolean isEmpty() { return data.isEmpty(); }
    boolean contains(T element) { return data.contains(element); }
    boolean isDisjoint(CustomSet<T> other) {
        for (T element : data) if (other.data.contains(element)) return false;
        return true;
    }
    boolean add(T element) { return data.add(element); }
    @Override public boolean equals(Object obj) {
        return obj instanceof CustomSet<?> other && data.equals(other.data);
    }
    @Override public int hashCode() { return data.hashCode(); }
    CustomSet<T> getIntersection(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : data) if (other.data.contains(element)) result.add(element);
        return result;
    }
    CustomSet<T> getUnion(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>(data); for (T element : other.data) result.add(element); return result;
    }
    CustomSet<T> getDifference(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : data) if (!other.data.contains(element)) result.add(element);
        return result;
    }
    boolean isSubset(CustomSet<T> other) { return other.data.containsAll(data); }
}
