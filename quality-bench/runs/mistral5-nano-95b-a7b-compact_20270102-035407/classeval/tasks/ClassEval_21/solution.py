from datetime import datetime


class Classroom:
    def __init__(self, id):
        self.id = id
        self.courses = []

    @staticmethod
    def _times(course):
        if isinstance(course, dict):
            start = course.get('start_time', course.get('start'))
            end = course.get('end_time', course.get('end'))
            return start, end
        if isinstance(course, (tuple, list)) and len(course) >= 2:
            return course[-2], course[-1]
        return getattr(course, 'start_time', None), getattr(course, 'end_time', None)

    def add_course(self, course):
        self.courses.append(course)

    def remove_course(self, course):
        if course in self.courses:
            self.courses.remove(course)
            return True
        return False

    def is_free_at(self, check_time):
        for course in self.courses:
            start, end = self._times(course)
            if start is not None and end is not None and start <= check_time <= end:
                return False
        return True

    def check_course_conflict(self, new_course):
        new_start, new_end = self._times(new_course)
        for course in self.courses:
            start, end = self._times(course)
            if new_start <= end and new_end >= start:
                return True
        return False
