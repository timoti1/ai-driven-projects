from collections import Counter


class ClassRegistrationSystem:
    def __init__(self):
        self.students = []
        self.students_registration_classes = {}

    @staticmethod
    def _name(student):
        return student.get('name') if isinstance(student, dict) else student[0] if isinstance(student, (tuple, list)) else student

    @staticmethod
    def _major(student):
        if isinstance(student, dict):
            return student.get('major')
        if isinstance(student, (tuple, list)) and len(student) > 1:
            return student[1]
        return None

    def register_student(self, student):
        name = self._name(student)
        if any(self._name(existing) == name for existing in self.students):
            return False
        self.students.append(student)
        self.students_registration_classes.setdefault(name, [])
        return True

    def register_class(self, student_name, class_name):
        if student_name not in self.students_registration_classes:
            return False
        classes = self.students_registration_classes[student_name]
        if isinstance(classes, list):
            classes.append(class_name)
        elif isinstance(classes, dict):
            classes[class_name] = classes.get(class_name, 0) + 1
        else:
            return False
        return True

    def get_students_by_major(self, major):
        return [self._name(student) for student in self.students if self._major(student) == major]

    def get_all_major(self):
        majors = []
        for student in self.students:
            major = self._major(student)
            if major is not None and major not in majors:
                majors.append(major)
        return majors

    def get_most_popular_class_in_major(self, major):
        names = set(self.get_students_by_major(major))
        counts = Counter()
        for name in names:
            classes = self.students_registration_classes.get(name, [])
            if isinstance(classes, dict):
                counts.update(classes)
            else:
                counts.update(classes)
        return counts.most_common(1)[0][0] if counts else None
