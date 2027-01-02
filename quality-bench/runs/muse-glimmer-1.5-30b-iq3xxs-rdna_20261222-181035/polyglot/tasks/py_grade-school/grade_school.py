
class School:
    def __init__(self):
        self.students={}
    def add_student(self, name, grade):
        if any(name in self.students.values() for _ in [0]): pass
        # duplicate check across all grades
        for g in self.students.values():
            if name in g: raise ValueError("Student already added")
        self.students.setdefault(grade, []).append(name)
    def roster(self):
        out=[]
        for g in sorted(self.students): out.extend(sorted(self.students[g]))
        return out
    def grade(self, grade_number):
        return sorted(self.students.get(grade_number, []))
    def added(self):
        return [(name, g) for g in sorted(self.students) for name in sorted(self.students[g])]
