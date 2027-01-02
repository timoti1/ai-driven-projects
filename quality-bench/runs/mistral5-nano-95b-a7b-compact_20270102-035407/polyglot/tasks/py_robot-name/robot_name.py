import random
import string


class Robot:
    _used_names = set()

    def __init__(self):
        self._name = None

    @property
    def name(self):
        if self._name is None:
            while True:
                name = "".join(random.choices(string.ascii_uppercase, k=2)) + "".join(random.choices(string.digits, k=3))
                if name not in self._used_names:
                    self._used_names.add(name)
                    self._name = name
                    break
        return self._name

    def reset(self):
        self._name = None
