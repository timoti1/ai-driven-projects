import java.util.ArrayList;
import java.util.Collection;
import java.util.List;

class CustomSet<T> {

    private final List<T> elements = new ArrayList<>();

    CustomSet() {
    }

    CustomSet(Collection<T> data) {
        for (T element : data) {
            add(element);
        }
    }

    boolean isEmpty() {
        return elements.isEmpty();
    }

    boolean contains(T element) {
        return elements.contains(element);
    }

    boolean isDisjoint(CustomSet<T> other) {
        for (T element : elements) {
            if (other.contains(element)) {
                return false;
            }
        }
        return true;
    }

    boolean add(T element) {
        if (elements.contains(element)) {
            return false;
        }
        elements.add(element);
        return true;
    }

    @Override
    public boolean equals(Object obj) {
        if (this == obj) {
            return true;
        }
        if (obj == null || getClass() != obj.getClass()) {
            return false;
        }
        CustomSet<?> other = (CustomSet<?>) obj;
        if (elements.size() != other.elements.size()) {
            return false;
        }
        for (T element : elements) {
            if (!other.elements.contains(element)) {
                return false;
            }
        }
        return true;
    }

    @Override
    public int hashCode() {
        int result = 0;
        for (T element : elements) {
            result = 31 * result + element.hashCode();
        }
        return result;
    }

    CustomSet<T> getIntersection(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : elements) {
            if (other.contains(element)) {
                result.add(element);
            }
        }
        return result;
    }

    CustomSet<T> getUnion(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : elements) {
            result.add(element);
        }
        for (T element : other.elements) {
            result.add(element);
        }
        return result;
    }

    CustomSet<T> getDifference(CustomSet<T> other) {
        CustomSet<T> result = new CustomSet<>();
        for (T element : elements) {
            if (!other.contains(element)) {
                result.add(element);
            }
        }
        return result;
    }

    boolean isSubset(CustomSet<T> other) {
        for (T element : elements) {
            if (!other.elements.contains(element)) {
                return false;
            }
        }
        return true;
    }
}
