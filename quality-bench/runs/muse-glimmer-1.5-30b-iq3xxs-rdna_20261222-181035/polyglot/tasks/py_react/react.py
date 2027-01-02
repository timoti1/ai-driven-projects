
class InputCell:
    def __init__(self, initial_value):
        self._value=initial_value
    @property
    def value(self): return self._value
    @value.setter
    def value(self, v):
        if self._value!=v:
            self._value=v
            # notify dependents via global registry
            for cell in list(_dependents.get(self,[])):
                cell._update()
class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs=inputs; self.compute_function=compute_function
        self._callbacks=[]; self._value=None
        for inp in inputs: _dependents.setdefault(inp, []).append(self)
        self._value=self.compute_function(*[i.value for i in inputs])
    @property
    def value(self): return self._value
    def _update(self):
        # propagate in order: first update inputs? inputs are already updated (they call _update on change)
        new=self.compute_function(*[i.value for i in self.inputs])
        if new!=self._value:
            self._value=new
            for cb in list(self._callbacks): cb(new)
            for dep in list(_dependents.get(self,[])): dep._update()
    def add_callback(self, callback): self._callbacks.append(callback)
    def remove_callback(self, callback):
        if callback in self._callbacks: self._callbacks.remove(callback)
_dependents={}
