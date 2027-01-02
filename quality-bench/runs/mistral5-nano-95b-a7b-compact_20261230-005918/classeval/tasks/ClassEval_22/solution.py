from collections import Counter


class ClassRegistrationSystem:
    """Register students and classes and summarize registrations."""

    def __init__(self):
        self.students = []
        self.students_registration_classes = {}

    @staticmethod
    def _name(student):
        if isinstance(student, dict):
            return student.get("name", student.get("student_name"))
        return getattr(student, "name", student if isinstance(student, str) else None)

    @staticmethod
    def _major(student):
        if isinstance(student, dict):
            return student.get("major")
        return getattr(student, "major", None)

    def register_student(self, student):
        name = self._name(student)
        if name is None or any(self._name(existing) == name for existing in self.students):
            return False
        self.students.append(student)
        self.students_registration_classes.setdefault(name, [])
        return True

    def register_class(self, student_name, class_name):
        if not any(self._name(student) == student_name for student in self.students):
            return False
        registrations = self.students_registration_classes.setdefault(student_name, [])
        if class_name in registrations:
            return False
        registrations.append(class_name)
        return True

    def get_students_by_major(self, major):
        return [self._name(student) for student in self.students if self._major(student) == major]

    def get_all_major(self):
        return list(dict.fromkeys(self._major(student) for student in self.students))

    def get_most_popular_class_in_major(self, major):
        names = set(self.get_students_by_major(major))
        counts = Counter(
            class_name
            for name in names
            for class_name in self.students_registration_classes.get(name, [])
        )
        if not counts:
            return None
        return counts.most_common(1)[0][0]
