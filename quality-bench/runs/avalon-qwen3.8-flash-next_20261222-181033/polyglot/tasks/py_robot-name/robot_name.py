import random
import string

_USED_NAMES = set()


def _generate_name():
    letters = string.ascii_uppercase
    while True:
        name = (
            random.choice(letters)
            + random.choice(letters)
            + "".join(random.choice(string.digits) for _ in range(3))
        )
        if name not in _USED_NAMES:
            _USED_NAMES.add(name)
            return name


class Robot:
    def __init__(self):
        self._name = None

    @property
    def name(self):
        if self._name is None:
            self._name = _generate_name()
        return self._name

    def reset(self):
        self._name = None
