class AssessmentSystem:
    """
    This is a class as an student assessment system, which supports add student, add course score, calculate GPA, and other functions for students and courses.
    """

    def __init__(self):
        """
        Initialize the students dict in assessment system.
        """
        self.students = {}

    def add_student(self, name, grade, major):
        """
        Add a new student into self.students dict.
        """
        self.students[name] = {
            'name': name,
            'grade': grade,
            'major': major,
            'courses': {},
        }

    def add_course_score(self, name, course, score):
        """
        Add score of a specific course for a student in self.students.
        """
        if name in self.students:
            self.students[name]['courses'][course] = score

    def get_gpa(self, name):
        """
        Get average grade of one student, or None if the student
        does not exist or has no course grades.
        """
        if name not in self.students:
            return None
        courses = self.students[name]['courses']
        if not courses:
            return None
        return sum(courses.values()) / len(courses)

    def get_all_students_with_fail_course(self):
        """
        Get all students who have any score below 60.
        """
        return [
            name for name, info in self.students.items()
            if any(score < 60 for score in info['courses'].values())
        ]

    def get_course_average(self, course):
        """
        Get the average score of a specific course, or None if nobody
        has a record of this course.
        """
        scores = [
            info['courses'][course] for info in self.students.values()
            if course in info['courses']
        ]
        if not scores:
            return None
        return sum(scores) / len(scores)

    def get_top_student(self):
        """
        Find the name of the student whose gpa is highest.
        """
        best_name = None
        best_gpa = None
        for name in self.students:
            gpa = self.get_gpa(name)
            if gpa is None:
                continue
            if best_gpa is None or gpa > best_gpa:
                best_gpa = gpa
                best_name = name
        return best_name