class InputCell:
    def __init__(self,initial_value):
        self.value=initial_value; self.observers=[]
    def set_value(self,v):
        if v==self.value: return
        self.value=v
        for o in list(self.observers): o._update()
class ComputeCell:
    def __init__(self,inputs,compute_function):
        self.inputs=inputs; self.fn=compute_function; self.callbacks=[]; self.observers=[]
        self.value=self.fn([i.value for i in inputs])
        for inp in inputs: inp.observers.append(self)
    def add_callback(self,cb): self.callbacks.append(cb)
    def remove_callback(self,cb): self.callbacks.remove(cb)
    def _update(self):
        new=self.fn([i.value for i in self.inputs])
        if new!=self.value:
            self.value=new
            for cb in list(self.callbacks): cb(new)
            for o in list(self.observers): o._update()
