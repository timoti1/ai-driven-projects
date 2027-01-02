export class InputCell {
  constructor(value) {
    this._value = value;
    this.dependents = [];
  }
  get value() { return this._value; }
  setValue(value) {
    if (value !== this._value) {
      this._value = value;
      for (const dependent of [...this.dependents]) dependent.recompute();
    }
  }
}

export class ComputeCell {
  constructor(inputCells, fn) {
    this.inputs = inputCells;
    this.fn = fn;
    this.callbacks = [];
    this.dependents = [];
    this._value = fn(...inputCells.map(cell => cell.value));
    for (const cell of inputCells) cell.dependents.push(this);
  }
  get value() { return this._value; }
  recompute() {
    const value = this.fn(...this.inputs.map(cell => cell.value));
    if (value !== this._value) {
      this._value = value;
      for (const callback of [...this.callbacks]) {
        if (typeof callback === 'function') callback();
        else if (callback && typeof callback.fn === 'function') callback.fn();
      }
      for (const dependent of [...this.dependents]) dependent.recompute();
    }
  }
  addCallback(callback) { this.callbacks.push(callback); }
  removeCallback(callback) {
    const index = this.callbacks.indexOf(callback);
    if (index >= 0) this.callbacks.splice(index, 1);
  }
}

export class CallbackCell {
  constructor(fn) { this.fn = fn; }
}
