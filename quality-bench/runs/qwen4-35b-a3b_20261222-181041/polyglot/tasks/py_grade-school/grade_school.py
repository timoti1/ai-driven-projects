class School:
    def __init__(self):
        self._students = {}   # grade -> set of names
        self._added = []      # (name, grade) in insertion order
        self._names = {}      # name -> grade

    def add_student(self, name, grade):
        if name in self._names:
            raise ValueError(f"{name} is already in the roster")
        self._students.setdefault(grade, set()).add(name)
        self._names[name] = grade
        self._added.append((name, grade))

    def roster(self):
        out = []
        for grade in sorted(self._students):
            out.extend(sorted(self._students[grade]))
        return out

    def grade(self, grade_number):
        return sorted(self._students.get(grade_number, set()))

    def added(self):
        return list(self._added)