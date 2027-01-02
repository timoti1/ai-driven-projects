class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._observers = []
        self._callbacks = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if new_value == self._value:
            return
        self._value = new_value
        _propagate(self)

    def _add_observer(self, cell):
        if cell not in self._observers:
            self._observers.append(cell)

    def _notify(self):
        for cell in self._observers:
            cell._recompute()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function(*[i.value for i in self._inputs])
        self._callbacks = []
        for cell in self._inputs:
            cell._add_observer(self)

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _recompute(self):
        new_value = self._compute_function(*[i.value for i in self._inputs])
        if new_value != self._value:
            self._value = new_value
            _notify_cell(self)

    def _notify(self):
        _notify_cell(self)


def _propagate(cell):
    """BFS from a changed cell; recompute dependents, then fire callbacks."""
    changed = set()
    queue = list(cell._observers)
    while queue:
        c = queue.pop(0)
        old = c._value
        new = c._compute_function(*[i.value for i in c._inputs])
        if new != old:
            c._value = new
            changed.add(c)
            queue.extend(c._observers)
    for c in changed:
        for cb in c._callbacks:
            cb()


def _notify_cell(cell):
    for cb in cell._callbacks:
        cb()