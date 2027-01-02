import random
import string

_used_names = set()


class Robot:
    def __init__(self):
        self._name = None
        self.name  # generate lazily? tests expect name available after reset only?

    @property
    def name(self):
        if self._name is None:
            self._name = self._generate()
        return self._name

    def _generate(self):
        while True:
            name = ("".join(random.choice(string.ascii_uppercase) for _ in range(2))
                    + "".join(random.choice(string.digits) for _ in range(3)))
            if name not in _used_names:
                _used_names.add(name)
                return name

    def reset(self):
        self._name = self._generate()