const observers = [];

class InputCell {
  constructor(value) {
    this._value = value;
  }

  get value() {
    return this._value;
  }

  setValue(value) {
    if (value === this._value) return;
    this._value = value;
    propagate();
  }
}

class ComputeCell {
  constructor(inputCells, fn) {
    this._inputs = inputCells;
    this._fn = fn;
    this._callbacks = [];
    this._value = undefined;
    this._computed = false;
    observers.push(this);
    this._recompute();
  }

  get value() {
    return this._value;
  }

  addCallback(cb) {
    this._callbacks.push(cb);
  }

  removeCallback(cb) {
    const i = this._callbacks.indexOf(cb);
    if (i !== -1) this._callbacks.splice(i, 1);
  }

  _recompute() {
    const oldValue = this._value;
    const newValue = this._fn(...this._inputs.map((c) => c.value));
    this._value = newValue;
    this._computed = true;
    return newValue !== oldValue;
  }
}

class CallbackCell {
  constructor(fn) {
    this._fn = fn;
  }

  get callback() {
    return this._fn;
  }
}

function propagate() {
  const changed = [];
  for (const cell of observers) {
    if (cell._recompute()) changed.push(cell);
  }
  for (const cell of changed) {
    for (const cb of cell._callbacks) {
      if (cb instanceof CallbackCell) cb._fn(cell.value);
      else cb(cell.value);
    }
  }
}

export { InputCell, ComputeCell, CallbackCell };