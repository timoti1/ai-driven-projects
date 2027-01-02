export class List {
  constructor(values = []) {
    this.values = values.slice();
  }

  append(other) {
    const source = other instanceof List ? other.values : other;
    const result = [];
    for (const item of this.values) result.push(item);
    for (const item of source) result.push(item);
    return new List(result);
  }

  concat(lists) {
    const result = [];
    for (const item of this.values) result.push(item);
    for (const list of lists) {
      const items = list instanceof List ? list.values : list;
      for (const item of items) result.push(item);
    }
    return new List(result);
  }

  filter(predicate) {
    const result = [];
    for (const item of this.values) {
      if (predicate(item)) result.push(item);
    }
    return new List(result);
  }

  map(fn) {
    const result = [];
    for (const item of this.values) result.push(fn(item));
    return new List(result);
  }

  length() {
    let count = 0;
    for (const _item of this.values) count += 1;
    return count;
  }

  foldl(fn, initial) {
    let accumulator = initial;
    for (const item of this.values) accumulator = fn(accumulator, item);
    return accumulator;
  }

  foldr(fn, initial) {
    let accumulator = initial;
    for (let index = this.values.length - 1; index >= 0; index -= 1) {
      accumulator = fn(accumulator, this.values[index]);
    }
    return accumulator;
  }

  reverse() {
    const result = [];
    for (let index = this.values.length - 1; index >= 0; index -= 1) {
      result.push(this.values[index]);
    }
    return new List(result);
  }
}
