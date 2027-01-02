export class Element {
  constructor(value, next = null) {
    this._value = value;
    this._next = next;
  }

  get value() {
    return this._value;
  }

  get next() {
    return this._next;
  }
}

export class List {
  constructor(values = []) {
    this._head = null;
    this._length = 0;
    const items = Array.isArray(values)
      ? values
      : values === undefined || values === null
        ? []
        : Array.from(values);
    for (const value of items) this.add(value);
  }

  add(nextValue) {
    this._head = new Element(nextValue, this._head);
    this._length += 1;
  }

  get length() {
    return this._length;
  }

  get head() {
    return this._head;
  }

  toArray() {
    const result = [];
    let current = this._head;
    while (current !== null) {
      result.push(current.value);
      current = current.next;
    }
    return result;
  }

  reverse() {
    const reversed = new List();
    let current = this._head;
    while (current !== null) {
      reversed.add(current.value);
      current = current.next;
    }
    return reversed;
  }
}
