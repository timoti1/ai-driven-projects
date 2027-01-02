class ClassRegistrationSystem:

    def __init__(self):
        self.students = []
        self.students_registration_classes = {}

    def register_student(self, student):
        self.students.append(student)
        name = student['name']
        if name not in self.students_registration_classes:
            self.students_registration_classes[name] = []

    def register_class(self, student_name, class_name):
        if student_name not in self.students_registration_classes:
            self.students_registration_classes[student_name] = []
        if class_name not in self.students_registration_classes[student_name]:
            self.students_registration_classes[student_name].append(class_name)

    def get_students_by_major(self, major):
        return [s for s in self.students if s['major'] == major]

    def get_all_major(self):
        majors = set(s['major'] for s in self.students)
        return sorted(majors)

    def get_most_popular_class_in_major(self, major):
        students_in_major = [s for s in self.students if s['major'] == major]
        class_count = {}
        for s in students_in_major:
            name = s['name']
            for cls in self.students_registration_classes.get(name, []):
                class_count[cls] = class_count.get(cls, 0) + 1
        if not class_count:
            return None
        return max(class_count, key=class_count.get)
