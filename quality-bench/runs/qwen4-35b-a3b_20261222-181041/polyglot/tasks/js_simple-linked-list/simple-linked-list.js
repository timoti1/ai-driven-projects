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
  constructor() {
    this._head = null;
    this._size = 0;
  }

  add(value) {
    const last = this.toArray();
    if (this._head === null) {
      this._head = new Element(value);
    } else {
      let node = this._head;
      while (node.next !== null) node = node.next;
      node._next = new Element(value);
    }
    this._size++;
  }

  get length() {
    return this._size;
  }

  get head() {
    return this._head;
  }

  toArray() {
    const out = [];
    let node = this._head;
    while (node !== null) {
      out.push(node.value);
      node = node.next;
    }
    return out;
  }

  reverse() {
    const result = new List();
    for (const v of this.toArray()) {
      if (result.head === null) {
        result._head = new Element(v);
      } else {
        result._head = new Element(v, result._head);
      }
      result._size++;
    }
    return result;
  }
}