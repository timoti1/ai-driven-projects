export class List {
  constructor(...values) {
    this.items = values.length === 1 && Array.isArray(values[0]) ? values[0].slice() : values;
  }

  _new(values) { return new List(values); }

  append(...values) {
    const additions = values.length === 1 && Array.isArray(values[0]) ? values[0] : values;
    const result = this.items.slice();
    for (const value of additions) result.push(value);
    return this._new(result);
  }

  concat(...lists) {
    const result = this.items.slice();
    for (const list of lists) {
      const values = list instanceof List ? list.items : list;
      for (const value of values) result.push(value);
    }
    return this._new(result);
  }

  filter(predicate) {
    const result = [];
    for (const value of this.items) if (predicate(value)) result.push(value);
    return this._new(result);
  }

  map(mapper) {
    const result = [];
    for (const value of this.items) result.push(mapper(value));
    return this._new(result);
  }

  length() {
    let result = 0;
    for (const _ of this.items) result++;
    return result;
  }

  foldl(reducer, initial) {
    let result = initial;
    for (const value of this.items) result = reducer(result, value);
    return result;
  }

  foldr(reducer, initial) {
    let result = initial;
    for (let i = this.items.length - 1; i >= 0; i--) result = reducer(this.items[i], result);
    return result;
  }

  reverse() {
    const result = [];
    for (let i = this.items.length - 1; i >= 0; i--) result.push(this.items[i]);
    return this._new(result);
  }
}
