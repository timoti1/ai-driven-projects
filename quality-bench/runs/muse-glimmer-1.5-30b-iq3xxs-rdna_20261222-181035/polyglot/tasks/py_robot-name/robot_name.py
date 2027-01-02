
import random, string
_used=set()
class Robot:
    def __init__(self):
        self._name=None
    @property
    def name(self):
        if self._name is None:
            while True:
                n=''.join(random.choices(string.ascii_uppercase, k=2))+''.join(random.choices('0123456789', k=3))
                if n not in _used: _used.add(n); self._name=n; break
        return self._name
    def reset(self): self._name=None
