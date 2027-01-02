class School:
    def __init__(self):
        self._db = {}
        self._added = []

    def add_student(self, name, grade):
        if any(name in students for students in self._db.values()):
            self._added.append(False)
            return
        self._db.setdefault(grade, []).append(name)
        self._added.append(True)

    def roster(self):
        return [
            name for grade in sorted(self._db) for name in sorted(self._db[grade])
        ]

    def grade(self, grade_number):
        return sorted(self._db.get(grade_number, []))

    def added(self):
        return list(self._added)
