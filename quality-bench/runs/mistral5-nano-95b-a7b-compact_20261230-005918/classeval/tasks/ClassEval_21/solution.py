from datetime import datetime


class Classroom:
    """A classroom schedule with conflict-aware course management."""

    def __init__(self, id):
        self.id = id
        self.courses = []

    @staticmethod
    def _times(course):
        if isinstance(course, dict):
            start = course.get("start_time", course.get("start", course.get("begin")))
            end = course.get("end_time", course.get("end", course.get("finish")))
            return start, end
        if isinstance(course, (tuple, list)) and len(course) >= 2:
            return course[0], course[1]
        return getattr(course, "start_time", None), getattr(course, "end_time", None)

    def add_course(self, course):
        if self.check_course_conflict(course):
            return False
        self.courses.append(course)
        return True

    def remove_course(self, course):
        try:
            self.courses.remove(course)
            return True
        except ValueError:
            return False

    def is_free_at(self, check_time):
        for course in self.courses:
            start, end = self._times(course)
            if start is not None and end is not None and start <= check_time <= end:
                return False
        return True

    def check_course_conflict(self, new_course):
        new_start, new_end = self._times(new_course)
        if new_start is None or new_end is None:
            return False
        for course in self.courses:
            start, end = self._times(course)
            if start is not None and end is not None and new_start <= end and new_end >= start:
                return True
        return False
