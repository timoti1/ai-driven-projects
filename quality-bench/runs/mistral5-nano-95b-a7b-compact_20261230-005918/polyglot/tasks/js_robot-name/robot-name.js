const usedNames = new Set();

export class Robot {
  constructor() {
    this.currentName = null;
  }

  get name() {
    if (this.currentName === null) {
      let name;
      do {
        name = String.fromCharCode(65 + Math.floor(Math.random() * 26)) +
          String.fromCharCode(65 + Math.floor(Math.random() * 26)) +
          `${Math.floor(Math.random() * 1000)}`.padStart(3, '0');
      } while (usedNames.has(name));
      usedNames.add(name);
      this.currentName = name;
    }
    return this.currentName;
  }

  getName() {
    return this.name;
  }

  reset() {
    this.currentName = null;
  }

  static releaseNames() {
    usedNames.clear();
  }
}
