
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
            # course may be dict with start/end or object with attributes, or tuple
            try:
                start=c.get('start') if isinstance(c,dict) else getattr(c,'start',None)
                end=c.get('end') if isinstance(c,dict) else getattr(c,'end',None)
            except Exception: continue
            if start is not None and end is not None and start<=check_time<=end: return False
        return True
    def check_course_conflict(self, new_course):
        # conflict if overlapping time; reuse is_free logic via start/end
        try:
            start=new_course.get('start') if isinstance(new_course,dict) else getattr(new_course,'start',None)
            end=new_course.get('end') if isinstance(new_course,dict) else getattr(new_course,'end',None)
        except Exception: return False
        if start is None or end is None: return False
        for c in self.courses:
            cs=c.get('start') if isinstance(c,dict) else getattr(c,'start',None)
            ce=c.get('end') if isinstance(c,dict) else getattr(c,'end',None)
            if cs is not None and ce is not None and start<ce and end>cs: return True
        return False
