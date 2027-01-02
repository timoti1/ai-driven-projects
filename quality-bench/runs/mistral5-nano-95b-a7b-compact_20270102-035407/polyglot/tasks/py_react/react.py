class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if new_value != self._value:
            self._value = new_value
            for dependent in list(self._dependents):
                dependent._recompute()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self.compute_function = compute_function
        self.callbacks = []
        self._dependents = []
        self._value = compute_function(*(cell.value for cell in self.inputs))
        for cell in self.inputs:
            cell._dependents.append(self)

    @property
    def value(self):
        return self._value

    def _recompute(self):
        new_value = self.compute_function(*(cell.value for cell in self.inputs))
        if new_value != self._value:
            self._value = new_value
            for callback in list(self.callbacks):
                callback()
            for dependent in list(self._dependents):
                dependent._recompute()

    def add_callback(self, callback):
        self.callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self.callbacks:
            self.callbacks.remove(callback)
