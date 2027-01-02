class ClassRegistrationSystem:
    def __init__(self): self.students=[]; self.students_registration_classes={}
    def register_student(self, student):
        self.students.append(student)
        if isinstance(student,dict) and 'name' in student: self.students_registration_classes.setdefault(student['name'],[])
    def register_class(self, student_name, class_name):
        self.students_registration_classes.setdefault(student_name,[]).append(class_name)
    def get_students_by_major(self, major):
        return [s for s in self.students if isinstance(s,dict) and s.get('major')==major]
    def get_all_major(self):
        return list({s.get('major') for s in self.students if isinstance(s,dict) and 'major' in s})
    def get_most_popular_class_in_major(self, major):
        from collections import Counter
        cnt=Counter()
        for s in self.students:
            if isinstance(s,dict) and s.get('major')==major:
                for c in self.students_registration_classes.get(s.get('name'),[]): cnt[c]+=1
        return cnt.most_common(1)[0][0] if cnt else None
