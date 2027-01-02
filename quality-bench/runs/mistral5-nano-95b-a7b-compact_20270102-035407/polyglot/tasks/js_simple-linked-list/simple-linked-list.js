export class Element {
  constructor(value, next = null) { this._value = value; this._next = next; }
  get value() { return this._value; }
  get next() { return this._next; }
}

export class List {
  constructor(values) {
    this._head = null;
    this._length = 0;
    if (values !== undefined) {
      const items = Array.isArray(values) ? values : [values];
      for (let i = items.length - 1; i >= 0; i--) this.add(items[i]);
    }
  }
  add(nextValue) {
    this._head = new Element(nextValue, this._head);
    this._length++;
  }
  get length() { return this._length; }
  get head() { return this._head; }
  toArray() {
    const result = [];
    let current = this._head;
    while (current) { result.push(current.value); current = current.next; }
    return result;
  }
  reverse() {
    const result = new List();
    let current = this._head;
    while (current) { result.add(current.value); current = current.next; }
    return result;
  }
}
