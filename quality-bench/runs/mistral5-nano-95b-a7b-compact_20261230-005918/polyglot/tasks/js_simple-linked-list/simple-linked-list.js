export class Element {
  constructor(value, next = null) {
    this.currentValue = value;
    this.nextElement = next;
  }

  get value() {
    return this.currentValue;
  }

  get next() {
    return this.nextElement;
  }
}

export class List {
  constructor(head = null) {
    this.first = head;
    let length = 0;
    for (let element = head; element !== null; element = element.next) length++;
    this.size = length;
  }

  add(nextValue) {
    this.first = new Element(nextValue, this.first);
    this.size++;
  }

  get length() {
    return this.size;
  }

  get head() {
    return this.first;
  }

  toArray() {
    const values = [];
    for (let element = this.first; element !== null; element = element.next) {
      values.push(element.value);
    }
    return values;
  }

  reverse() {
    const reversed = new List();
    for (let element = this.first; element !== null; element = element.next) {
      reversed.add(element.value);
    }
    return reversed;
  }
}
