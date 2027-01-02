
class ClassRegistrationSystem:
    def __init__(self):
        self.students=[]; self.students_registration_classes={}
    def register_student(self, student):
        # student dict with name/major or object
        self.students.append(student)
        name=student.get('name') if isinstance(student,dict) else getattr(student,'name',None)
        if name not in self.students_registration_classes: self.students_registration_classes[name]=[]
        return True
    def register_class(self, student_name, class_name):
        if student_name not in self.students_registration_classes: self.students_registration_classes[student_name]=[]
        self.students_registration_classes[student_name].append(class_name); return True
    def get_students_by_major(self, major):
        res=[]
        for s in self.students:
            m=s.get('major') if isinstance(s,dict) else getattr(s,'major',None)
            if m==major: res.append(s)
        return res
    def get_all_major(self):
        return list({(s.get('major') if isinstance(s,dict) else getattr(s,'major',None)) for s in self.students})
    def get_most_popular_class_in_major(self, major):
        from collections import Counter
        cnt=Counter()
        majors={ (s.get('name') if isinstance(s,dict) else getattr(s,'name',None)): (s.get('major') if isinstance(s,dict) else getattr(s,'major',None)) for s in self.students}
        for name, classes in self.students_registration_classes.items():
            if majors.get(name)==major:
                for c in classes: cnt[c]+=1
        return cnt.most_common(1)[0][0] if cnt else None
