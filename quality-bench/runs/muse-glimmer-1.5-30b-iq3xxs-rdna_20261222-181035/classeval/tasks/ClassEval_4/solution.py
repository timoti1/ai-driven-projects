
class AssessmentSystem:
    def __init__(self): self.students={}
    def add_student(self, name, grade, major):
        self.students[name]={'name':name,'grade':grade,'major':major,'courses':{}}
    def add_course_score(self, name, course, score):
        if name not in self.students: self.students[name]={'name':name,'grade':None,'major':None,'courses':{}}
        self.students[name]['courses'][course]=score
    def get_gpa(self, name):
        s=self.students.get(name)
        if not s or not s.get('courses'): return None
        return sum(s['courses'].values())/len(s['courses'])
    def get_all_students_with_fail_course(self):
        return [n for n,s in self.students.items() if any(v<60 for v in s.get('courses',{}).values())]
    def get_course_average(self, course):
        vals=[s['courses'][course] for s in self.students.values() if course in s.get('courses',{})]
        return sum(vals)/len(vals) if vals else None
    def get_top_student(self):
        best=None; best_gpa=None
        for n in self.students:
            g=self.get_gpa(n)
            if g is not None and (best_gpa is None or g>best_gpa): best, best_gpa=n,g
        return best
