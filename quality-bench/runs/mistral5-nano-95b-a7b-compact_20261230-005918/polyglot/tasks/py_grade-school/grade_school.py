class School:
    def __init__(self):
        self.students = []

    def add_student(self, name, grade):
        if any(student_name == name for student_name, _ in self.students):
            raise ValueError(f"{name} has already been added")
        self.students.append((name, grade))

    def roster(self):
        return sorted(self.students, key=lambda student: (student[1], student[0]))

    def grade(self, grade_number):
        return sorted(name for name, grade in self.students if grade == grade_number)

    def added(self):
        return [name for name, _ in self.students]
