from datetime import datetime


class Classroom:

    def __init__(self, id):
        self.id = id
        self.courses = []

    def add_course(self, course):
        self.courses.append(course)

    def remove_course(self, course):
        if course in self.courses:
            self.courses.remove(course)

    def is_free_at(self, check_time):
        for course in self.courses:
            start = course['start_time']
            end = course['end_time']
            if start <= check_time < end:
                return False
        return True

    def check_course_conflict(self, new_course):
        new_start = new_course['start_time']
        new_end = new_course['end_time']
        for course in self.courses:
            if new_start < course['end_time'] and course['start_time'] < new_end:
                return True
        return False
