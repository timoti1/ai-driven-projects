from datetime import datetime


def _get_times(course):
    """Return (start, end) of a course-like object (duck typing)."""
    candidates = (('start', 'end'), ('start_time', 'end_time'), ('begin', 'finish'))
    for a_name, b_name in candidates:
        if isinstance(course, dict):
            if a_name in course:
                return course.get(a_name), course.get(b_name)
        else:
            a = getattr(course, a_name, None)
            if a is not None:
                return a, getattr(course, b_name, None)
    return None, None


class Classroom:

    def __init__(self, id):
        self.id = id
        self.courses = []

    def add_course(self, course):
        """Add a course to the classroom unless it is already there."""
        if not any(existing == course for existing in self.courses):
            self.courses.append(course)

    def remove_course(self, course):
        """Remove a course from the classroom if present."""
        if any(existing == course for existing in self.courses):
            self.courses = [c for c in self.courses if c != course]

    def is_free_at(self, check_time):
        """Return True if no course occupies check_time."""
        for course in self.courses:
            start, end = _get_times(course)
            if start is None or end is None:
                continue
            if start <= check_time < end:
                return False
        return True

    def check_course_conflict(self, new_course):
        """Return True if new_course overlaps with any existing course."""
        ns, ne = _get_times(new_course)
        if ns is None or ne is None:
            return False
        for course in self.courses:
            s, e = _get_times(course)
            if s is None or e is None:
                continue
            if ns < e and s < ne:
                return True
        return False