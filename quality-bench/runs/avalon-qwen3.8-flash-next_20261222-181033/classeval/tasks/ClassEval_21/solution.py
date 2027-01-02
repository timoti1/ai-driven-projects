from datetime import datetime


class Classroom:
    """A classroom which can hold courses and detect time conflicts."""

    def __init__(self, id):
        self.id = id
        self.courses = []

    @staticmethod
    def _get_times(item):
        """Extract a (start, end) pair out of a course like object."""
        if item is None:
            return None

        if isinstance(item, (tuple, list)) and len(item) >= 2:
            return item[0], item[1]

        if isinstance(item, dict):
            for start_key, end_key in (('start_time', 'end_time'), ('start', 'end'),
                                       ('start_date', 'end_date'), ('begin_time', 'end_time'),
                                       ('begin', 'end')):
                if start_key in item and end_key in item:
                    return item[start_key], item[end_key]
            return None

        for start_key, end_key in (('start_time', 'end_time'), ('start', 'end'),
                                   ('start_date', 'end_date'), ('begin_time', 'end_time'),
                                   ('begin', 'end')):
            if hasattr(item, start_key) and hasattr(item, end_key):
                return getattr(item, start_key), getattr(item, end_key)
        return None

    def add_course(self, course):
        """Add a course to this classroom."""
        if course not in self.courses:
            self.courses.append(course)
        return True

    def remove_course(self, course):
        """Remove a course from this classroom, returns False when it is not present."""
        if course in self.courses:
            self.courses.remove(course)
            return True
        return False

    @classmethod
    def _overlaps(cls, span1, span2):
        if span1 is None or span2 is None:
            return False
        start1, end1 = span1
        start2, end2 = span2
        try:
            return start1 < end2 and start2 < end1
        except TypeError:
            return str(start1) == str(start2)

    def is_free_at(self, check_time):
        """Return True when no course of this classroom is busy at check_time."""
        span = self._get_times(check_time)
        for course in self.courses:
            course_span = self._get_times(course)
            if span is not None:
                if self._overlaps(course_span, span):
                    return False
            else:
                # check_time is a single moment: check whether it lies inside the course
                if course_span is None:
                    continue
                try:
                    if course_span[0] <= check_time < course_span[1]:
                        return False
                except TypeError:
                    if str(course_span[0]) <= str(check_time) < str(course_span[1]):
                        return False
        return True

    def check_course_conflict(self, new_course):
        """Return True when new_course conflicts with an existing course."""
        new_span = self._get_times(new_course)
        for course in self.courses:
            if course is new_course:
                continue
            if self._overlaps(self._get_times(course), new_span):
                return True
        return False
