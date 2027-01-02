class AssessmentSystem:
    def __init__(self): self.students={}
    def add_student(self, name, grade, major):
        self.students[name]={'name':name,'grade':grade,'major':major,'courses':{}}
    def add_course_score(self, name, course, score):
        if name in self.students: self.students[name]['courses'][course]=score
    def get_gpa(self, name):
        if name not in self.students or not self.students[name].get('courses'): return None
        cs=list(self.students[name]['courses'].values()); return sum(cs)/len(cs)
    def get_all_students_with_fail_course(self):
        return [n for n,s in self.students.items() if any(v<60 for v in s.get('courses',{}).values())]
    def get_course_average(self, course):
        vals=[s['courses'][course] for s in self.students.values() if course in s.get('courses',{})]
        return sum(vals)/len(vals) if vals else None
    def get_top_student(self):
        best=None; bestg=-1
        for n in self.students:
            g=self.get_gpa(n)
            if g is not None and g>bestg: bestg=g; best=n
        return best
