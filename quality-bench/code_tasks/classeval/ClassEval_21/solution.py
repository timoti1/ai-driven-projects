from datetime import datetime

class Classroom:

    def __init__(self, id):
        self.id = id
        self.courses = []

    def add_course(self, course):
        pass

    def remove_course(self, course):
        pass

    def is_free_at(self, check_time):
        pass

    def check_course_conflict(self, new_course):
        pass
