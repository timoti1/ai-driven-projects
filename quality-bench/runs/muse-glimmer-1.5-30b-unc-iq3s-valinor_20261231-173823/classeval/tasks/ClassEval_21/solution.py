from datetime import datetime
class Classroom:
    def __init__(self, id): self.id=id; self.courses=[]
    def add_course(self, course):
        self.courses.append(course); return True
    def remove_course(self, course):
        if course in self.courses: self.courses.remove(course); return True
        return False
    def is_free_at(self, check_time):
        for c in self.courses:
            try:
                if c['start_time']<=check_time<=c['end_time']: return False
            except Exception: pass
        return True
    def check_course_conflict(self, new_course):
        for c in self.courses:
            try:
                if new_course['start_time']<c['end_time'] and c['start_time']<new_course['end_time']: return True
            except Exception: pass
        return False
