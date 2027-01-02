export class List {
  constructor() {}

  static append(list1, list2) {
    const result = [];
    for (const item of list1) result[result.length] = item;
    for (const item of list2) result[result.length] = item;
    return result;
  }

  static concat(lists) {
    const result = [];
    for (const list of lists) for (const item of list) result[result.length] = item;
    return result;
  }

  static filter(predicate, list) {
    const result = [];
    for (const item of list) if (predicate(item)) result[result.length] = item;
    return result;
  }

  static map(function_, list) {
    const result = [];
    for (const item of list) result[result.length] = function_(item);
    return result;
  }

  static length(list) {
    let count = 0;
    for (const _ of list) count++;
    return count;
  }

  static foldl(function_, list, initial) {
    let accumulator = initial;
    for (const item of list) accumulator = function_(accumulator, item);
    return accumulator;
  }

  static foldr(function_, list, initial) {
    let accumulator = initial;
    for (let index = list.length - 1; index >= 0; index--) {
      accumulator = function_(list[index], accumulator);
    }
    return accumulator;
  }

  static reverse(list) {
    const result = [];
    for (let index = list.length - 1; index >= 0; index--) result[result.length] = list[index];
    return result;
  }

  append(...args) { return List.append(...args); }
  concat(...args) { return List.concat(...args); }
  filter(...args) { return List.filter(...args); }
  map(...args) { return List.map(...args); }
  length(...args) { return List.length(...args); }
  foldl(...args) { return List.foldl(...args); }
  foldr(...args) { return List.foldr(...args); }
  reverse(...args) { return List.reverse(...args); }
}
