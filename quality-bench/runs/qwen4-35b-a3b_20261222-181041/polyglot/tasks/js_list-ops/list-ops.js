export class List {
  constructor(items = []) {
    this._items = items instanceof List ? [...items._items] : [...items];
  }

  toArray() {
    return [...this._items];
  }

  [Symbol.iterator]() {
    return this._items[Symbol.iterator]();
  }

  _other(other) {
    return other instanceof List ? other._items : other;
  }

  append(other) {
    return [...this._items, ...this._other(other)];
  }

  concat(lists) {
    const out = [];
    for (const lst of lists) {
      for (const item of this._other(lst)) out.push(item);
    }
    return out;
  }

  filter(predicate) {
    const out = [];
    for (const item of this._items) {
      if (predicate(item)) out.push(item);
    }
    return out;
  }

  map(fn) {
    const out = [];
    for (const item of this._items) out.push(fn(item));
    return out;
  }

  length() {
    let n = 0;
    for (const _ of this._items) n++;
    return n;
  }

  foldl(fn, initial) {
    let acc = initial;
    for (const item of this._items) acc = fn(acc, item);
    return acc;
  }

  foldr(fn, initial) {
    let acc = initial;
    for (let i = this._items.length - 1; i >= 0; i--) acc = fn(this._items[i], acc);
    return acc;
  }

  reverse() {
    const out = [];
    for (let i = this._items.length - 1; i >= 0; i--) out.push(this._items[i]);
    return out;
  }
}