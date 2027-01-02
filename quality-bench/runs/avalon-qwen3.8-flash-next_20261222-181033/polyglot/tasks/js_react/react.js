class Graph {
  constructor() {
    this.dependents = [];
  }
}

function downstream(cell) {
  const seen = new Set();
  const order = [];
  const visit = (node) => {
    for (const dependent of node.dependents || []) {
      if (!seen.has(dependent)) {
        seen.add(dependent);
        visit(dependent);
      }
    }
    order.push(node);
  };
  visit(cell);
  order.reverse();
  return order.slice(1);
}

export class InputCell extends Graph {
  constructor(value) {
    super();
    this._value = value;
  }

  get value() {
    return this._value;
  }

  setValue(value) {
    this._value = value;
    const cells = downstream(this);
    const previous = cells.map((cell) => cell.value);
    for (const cell of cells) cell._recompute();
    for (let index = 0; index < cells.length; index += 1) {
      const cell = cells[index];
      if (cell.value !== previous[index]) cell._fire();
    }
  }
}

export class ComputeCell extends Graph {
  constructor(inputCells, fn) {
    super();
    this.inputs = inputCells.slice();
    this.fn = fn;
    this.callbacks = [];
    for (const cell of this.inputs) cell.dependents.push(this);
    this._value = this.fn(this.inputs.map((cell) => cell.value));
  }

  get value() {
    return this._value;
  }

  _recompute() {
    this._value = this.fn(this.inputs.map((cell) => cell.value));
  }

  _fire() {
    for (const callback of this.callbacks.slice()) {
      notifyCallback(callback, this._value);
    }
  }

  addCallback(cb) {
    this.callbacks.push(cb);
  }

  removeCallback(cb) {
    const index = this.callbacks.indexOf(cb);
    if (index >= 0) this.callbacks.splice(index, 1);
  }
}

function notifyCallback(callback, value) {
  if (callback && typeof callback.fn === 'function') {
    if (Array.isArray(callback.values)) callback.values.push(callback.fn(value));
    else callback.fn(value);
    return;
  }
  if (callback && typeof callback.execute === 'function') {
    callback.execute(value);
    return;
  }
  if (typeof callback === 'function') callback(value);
}

export class CallbackCell {
  constructor(fn) {
    this._fn = fn;
    this._values = [];
  }

  get values() {
    return this._values;
  }

  get fn() {
    return this._fn;
  }

  get func() {
    return this._fn;
  }
}
