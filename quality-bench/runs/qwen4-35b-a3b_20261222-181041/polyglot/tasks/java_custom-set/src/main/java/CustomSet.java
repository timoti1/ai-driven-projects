import java.util.Collection;
import java.util.HashSet;
import java.util.Set;

class CustomSet<T> {

    private final Set<T> elements = new HashSet<>();

    CustomSet() {
    }

    CustomSet(Collection<T> data) {
        elements.addAll(data);
    }

    boolean isEmpty() {
        return elements.isEmpty();
    }

    boolean contains(T element) {
        return elements.contains(element);
    }

    boolean isDisjoint(CustomSet<T> other) {
        for (T element : other.elements) {
            if (elements.contains(element)) {
                return false;
            }
        }
        return true;
    }

    boolean add(T element) {
        return elements.add(element);
    }

    @Override
    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (!(obj instanceof CustomSet)) {
            return false;
        }
        CustomSet<T> other = (CustomSet<T>) obj;
        return elements.equals(other.elements);
    }

    CustomSet<T> getIntersection(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : elements) {
            if (other.elements.contains(element)) {
                result.elements.add(element);
            }
        }
        return result;
    }

    CustomSet<T> getUnion(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        result.elements.addAll(elements);
        result.elements.addAll(other.elements);
        return result;
    }

    CustomSet<T> getDifference(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : elements) {
            if (!other.elements.contains(element)) {
                result.elements.add(element);
            }
        }
        return result;
    }

    boolean isSubset(CustomSet<T> other) {
        return other.elements.containsAll(elements);
    }
}