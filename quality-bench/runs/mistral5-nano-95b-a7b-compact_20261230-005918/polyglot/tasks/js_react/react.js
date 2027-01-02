function addDependent(cell, dependent) {
  if (!cell.dependents) cell.dependents = new Set();
  cell.dependents.add(dependent);
}

function refresh(input) {
  const affected = new Set();
  const pending = [input];
  while (pending.length) {
    const cell = pending.pop();
    if (!cell.dependents) continue;
    for (const dependent of cell.dependents) {
      if (!affected.has(dependent)) {
        affected.add(dependent);
        pending.push(dependent);
      }
    }
  }
  const computeCells = [...affected].filter(cell => cell instanceof ComputeCell);
  const remaining = new Set(computeCells);
  const ordered = [];
  while (remaining.size) {
    let progressed = false;
    for (const cell of remaining) {
      if (cell.inputCells.every(dependency => !remaining.has(dependency))) {
        ordered.push(cell);
        remaining.delete(cell);
        progressed = true;
      }
    }
    if (!progressed) {
      ordered.push(...remaining);
      remaining.clear();
    }
  }
  const changed = [];
  for (const cell of ordered) {
    const value = cell.compute();
    if (!Object.is(value, cell.currentValue)) {
      cell.currentValue = value;
      changed.push(cell);
    }
  }
  for (const cell of changed) cell.notify();
}

export class InputCell {
  constructor(value) {
    this.currentValue = value;
    this.dependents = new Set();
  }

  get value() {
    return this.currentValue;
  }

  setValue(value) {
    this.currentValue = value;
    refresh(this);
  }
}

export class ComputeCell {
  constructor(inputCells, fn) {
    this.inputCells = [...inputCells];
    this.fn = fn;
    this.callbacks = new Set();
    this.dependents = new Set();
    this.currentValue = this.compute();
    for (const input of this.inputCells) addDependent(input, this);
  }

  get value() {
    return this.currentValue;
  }

  compute() {
    return this.fn(...this.inputCells.map(input => input.value));
  }

  addCallback(callback) {
    this.callbacks.add(callback);
  }

  removeCallback(callback) {
    this.callbacks.delete(callback);
  }

  notify() {
    for (const callback of this.callbacks) {
      if (typeof callback === 'function') callback(this.currentValue);
      else if (typeof callback.notify === 'function') callback.notify(this.currentValue);
      else if (typeof callback.setValue === 'function') callback.setValue(this.currentValue);
    }
  }
}

export class CallbackCell {
  constructor(fn) {
    this.fn = fn;
    this.currentValue = fn;
    this.dependents = new Set();
  }

  get value() {
    return this.currentValue;
  }

  setValue(value) {
    this.currentValue = value;
    refresh(this);
  }

  notify(value) {
    if (typeof this.fn === 'function') this.fn(value);
  }
}
