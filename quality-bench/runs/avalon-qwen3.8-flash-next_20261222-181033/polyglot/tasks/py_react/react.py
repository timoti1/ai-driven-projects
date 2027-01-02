class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self.dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value
        cells = _downstream(self)
        previous = {id(cell): cell.value for cell in cells}
        for cell in cells:
            cell._recompute()
        for cell in cells:
            if cell.value != previous[id(cell)]:
                for callback in list(cell.callbacks):
                    callback(cell.value)


def _downstream(cell):
    """Return compute cells reachable from `cell` in topological order."""
    seen = set()
    order = []

    def visit(node):
        for dependent in getattr(node, "dependents", []):
            if id(dependent) not in seen:
                seen.add(id(dependent))
                visit(dependent)
        order.append(node)

    visit(cell)
    order.reverse()
    return order[1:]


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self.compute_function = compute_function
        self.callbacks = []
        self.dependents = []
        for cell in self.inputs:
            cell.dependents.append(self)
        self._value = self.compute_function(*[cell.value for cell in self.inputs])

    @property
    def value(self):
        return self._value

    def _recompute(self):
        self._value = self.compute_function(*[cell.value for cell in self.inputs])

    def add_callback(self, callback):
        self.callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self.callbacks:
            self.callbacks.remove(callback)
