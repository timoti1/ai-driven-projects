export class Robot {
  static usedNames = new Set();

  constructor() { this._name = null; }

  get name() {
    if (this._name === null) {
      do {
        this._name = Array.from({ length: 2 }, () => String.fromCharCode(65 + Math.floor(Math.random() * 26))).join('')
          + Array.from({ length: 3 }, () => Math.floor(Math.random() * 10)).join('');
      } while (Robot.usedNames.has(this._name));
      Robot.usedNames.add(this._name);
    }
    return this._name;
  }

  reset() { this._name = null; }

  static releaseNames() { Robot.usedNames.clear(); }
}
