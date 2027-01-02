from collections import Counter


def _attr(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class ClassRegistrationSystem:

    def __init__(self):
        self.students = []
        self.students_registration_classes = {}

    def register_student(self, student):
        """Register a student if not already registered."""
        name = _attr(student, 'name')
        if name is not None and any(_attr(s, 'name') == name for s in self.students):
            return False
        self.students.append(student)
        return True

    def register_class(self, student_name, class_name):
        """Register a class for a student."""
        if student_name not in self.students_registration_classes:
            self.students_registration_classes[student_name] = []
        if class_name not in self.students_registration_classes[student_name]:
            self.students_registration_classes[student_name].append(class_name)

    def get_students_by_major(self, major):
        """Return the list of students with the given major."""
        return [s for s in self.students if _attr(s, 'major') == major]

    def get_all_major(self):
        """Return the list of all majors."""
        return list(dict.fromkeys(_attr(s, 'major') for s in self.students))

    def get_most_popular_class_in_major(self, major):
        """Return the most popular class name among students of the major."""
        counts = Counter()
        for s in self.students:
            if _attr(s, 'major') == major:
                for cls in self.students_registration_classes.get(_attr(s, 'name'), []):
                    counts[cls] += 1
        if not counts:
            return None
        return counts.most_common(1)[0][0]