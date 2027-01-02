class School:
    def __init__(self):
        self.students={}
    def add_student(self,name,grade):
        self.students.setdefault(grade,[]).append(name)
    def roster(self):
        return sorted(sum(self.students.values(),[]))
    def grade(self,grade_number):
        return sorted(self.students.get(grade_number,[]))
    def added(self):
        return self.students
