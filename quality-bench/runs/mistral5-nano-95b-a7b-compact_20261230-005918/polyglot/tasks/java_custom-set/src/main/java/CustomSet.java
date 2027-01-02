import java.util.Collection;
import java.util.HashSet;
import java.util.Set;

class CustomSet<T> {
    private final Set<T> elements;

    CustomSet() {
        this.elements = new HashSet<>();
    }

    CustomSet(Collection<T> data) {
        this.elements = new HashSet<>(data);
    }

    boolean isEmpty() {
        return elements.isEmpty();
    }

    boolean contains(T element) {
        return elements.contains(element);
    }

    boolean isDisjoint(CustomSet<T> other) {
        if (other == null) throw new IllegalArgumentException("Other set must not be null");
        for (T element : elements) {
            if (other.elements.contains(element)) return false;
        }
        return true;
    }

    boolean add(T element) {
        return elements.add(element);
    }

    @Override
    public boolean equals(Object obj) {
        if (this == obj) return true;
        if (!(obj instanceof CustomSet<?> other)) return false;
        return elements.equals(other.elements);
    }

    CustomSet<T> getIntersection(CustomSet<T> other) {
        if (other == null) throw new IllegalArgumentException("Other set must not be null");
        final CustomSet<T> intersection = new CustomSet<>();
        for (T element : elements) {
            if (other.elements.contains(element)) intersection.add(element);
        }
        return intersection;
    }

    CustomSet<T> getUnion(CustomSet<T> other) {
        if (other == null) throw new IllegalArgumentException("Other set must not be null");
        final CustomSet<T> union = new CustomSet<>(elements);
        for (T element : other.elements) union.add(element);
        return union;
    }

    CustomSet<T> getDifference(CustomSet<T> other) {
        if (other == null) throw new IllegalArgumentException("Other set must not be null");
        final CustomSet<T> difference = new CustomSet<>();
        for (T element : elements) {
            if (!other.elements.contains(element)) difference.add(element);
        }
        return difference;
    }

    boolean isSubset(CustomSet<T> other) {
        if (other == null) throw new IllegalArgumentException("Other set must not be null");
        return other.elements.containsAll(elements);
    }
}
