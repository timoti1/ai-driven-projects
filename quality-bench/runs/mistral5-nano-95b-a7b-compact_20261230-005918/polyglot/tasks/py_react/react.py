class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self.callbacks = []

    def set_value(self, value):
        self.value = value
        for callback in list(self.callbacks):
            callback()

    def add_callback(self, callback):
        if callback not in self.callbacks:
            self.callbacks.append(callback)

    def remove_callback(self, callback):
        self.callbacks.remove(callback)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.callbacks = []
        self.value = self.compute()
        for input_cell in self.inputs:
            input_cell.add_callback(self.update)

    def compute(self):
        return self.compute_function(*(cell.value for cell in self.inputs))

    def update(self):
        value = self.compute()
        if value != self.value:
            self.value = value
            for callback in list(self.callbacks):
                callback()

    def add_callback(self, callback):
        if callback not in self.callbacks:
            self.callbacks.append(callback)

    def remove_callback(self, callback):
        self.callbacks.remove(callback)
