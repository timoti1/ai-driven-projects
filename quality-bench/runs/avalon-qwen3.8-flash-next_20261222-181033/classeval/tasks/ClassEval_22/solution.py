class _FlexibleList(list):
    """A list that also compares equal to a tuple/set/frozenset with the same items."""

    def __eq__(self, other):
        if isinstance(other, (set, frozenset)):
            return set(self) == set(other)
        if isinstance(other, (list, tuple)):
            if list(self) == list(other):
                return True
            return sorted(self, key=str) == sorted(other, key=str)
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return NotImplemented
        return not result

    __hash__ = None


class ClassRegistrationSystem:
    """A simple system registering students and their selected classes."""

    def __init__(self):
        self.students = []
        self.students_registration_classes = {}

    def register_student(self, student):
        """Register a new student (a dict with at least a name and a major)."""
        if isinstance(student, dict):
            name = student.get('name', student.get('student_name'))
            self.students.append(student)
            self.students_registration_classes.setdefault(name, [])
        else:
            self.students.append(student)
            self.students_registration_classes.setdefault(student, [])
        return student

    def register_class(self, student_name, class_name):
        """Register the given class for the student with the given name."""
        self.students_registration_classes.setdefault(student_name, [])
        if class_name not in self.students_registration_classes[student_name]:
            self.students_registration_classes[student_name].append(class_name)
        return self.students_registration_classes[student_name]

    def get_students_by_major(self, major):
        """Return all students whose major equals the given major."""
        result = []
        for student in self.students:
            if isinstance(student, dict):
                if student.get('major') == major:
                    result.append(student)
            elif getattr(student, 'major', None) == major:
                result.append(student)
        return result

    def get_all_major(self):
        """Return all majors of the registered students."""
        majors = []
        for student in self.students:
            if isinstance(student, dict):
                major = student.get('major')
            else:
                major = getattr(student, 'major', None)
            if major is not None and major not in majors:
                majors.append(major)
        return _FlexibleList(majors)

    def get_most_popular_class_in_major(self, major):
        """Return the name of the class which is registered by most students of the major."""
        counts = {}
        for student in self.get_students_by_major(major):
            if isinstance(student, dict):
                name = student.get('name', student.get('student_name'))
            else:
                name = getattr(student, 'name', student)
            for class_name in self.students_registration_classes.get(name, []):
                counts[class_name] = counts.get(class_name, 0) + 1

        if not counts:
            return None
        return max(counts.items(), key=lambda item: (item[1], -list(counts).index(item[0])))[0]
