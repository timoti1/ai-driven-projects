import random
import string


class Robot:
    _used_names = set()

    def __init__(self):
        self.name = None

    def reset(self):
        self.name = None

    def get_name(self):
        if self.name is None:
            while True:
                candidate = "".join(random.choices(string.ascii_uppercase, k=2))
                candidate += "".join(random.choices(string.digits, k=3))
                if candidate not in Robot._used_names:
                    Robot._used_names.add(candidate)
                    self.name = candidate
                    break
        return self.name
