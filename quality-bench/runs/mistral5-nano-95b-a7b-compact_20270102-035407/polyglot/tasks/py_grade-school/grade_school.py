class School:
    def __init__(self):
        self._grades = {}
        self._students = set()

    def add_student(self, name, grade):
        if name in self._students:
            raise ValueError(f"{name} is already enrolled")
        self._students.add(name)
        self._grades.setdefault(grade, []).append(name)
        self._grades[grade].sort()

    def roster(self):
        return [name for grade in sorted(self._grades)
                for name in sorted(self._grades[grade])]

    def grade(self, grade_number):
        return sorted(self._grades.get(grade_number, []))

    def added(self):
        return sorted(self._students)
