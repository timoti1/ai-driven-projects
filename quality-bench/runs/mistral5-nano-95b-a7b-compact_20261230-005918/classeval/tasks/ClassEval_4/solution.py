class AssessmentSystem:
    """Maintain students, their majors, and course scores."""

    def __init__(self):
        self.students = {}

    def add_student(self, name, grade, major):
        self.students[name] = {
            "name": name,
            "grade": grade,
            "major": major,
            "courses": {},
        }

    def add_course_score(self, name, course, score):
        if name in self.students:
            self.students[name]["courses"][course] = score

    def get_gpa(self, name):
        student = self.students.get(name)
        if not student or not student["courses"]:
            return None
        scores = student["courses"].values()
        return sum(scores) / len(scores)

    def get_all_students_with_fail_course(self):
        return [
            name for name, student in self.students.items()
            if any(score < 60 for score in student["courses"].values())
        ]

    def get_course_average(self, course):
        scores = [
            student["courses"][course]
            for student in self.students.values()
            if course in student["courses"]
        ]
        return sum(scores) / len(scores) if scores else None

    def get_top_student(self):
        students = [(name, self.get_gpa(name)) for name in self.students]
        students = [(name, gpa) for name, gpa in students if gpa is not None]
        if not students:
            return None
        return max(students, key=lambda item: item[1])[0]
