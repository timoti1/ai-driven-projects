let usedNames = new Set();

function randomName() {
  const letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const digits = '0123456789';
  for (;;) {
    let name = '';
    name += letters[Math.floor(Math.random() * 26)];
    name += letters[Math.floor(Math.random() * 26)];
    for (let i = 0; i < 3; i += 1) name += digits[Math.floor(Math.random() * 10)];
    if (!usedNames.has(name)) {
      usedNames.add(name);
      return name;
    }
  }
}

export class Robot {
  constructor() {
    this._name = randomName();
  }

  get name() {
    if (!this._name) this._name = randomName();
    return this._name;
  }

  reset() {
    this._name = randomName();
  }

  release() {
    if (this._name) usedNames.delete(this._name);
    this._name = null;
  }
}

Robot.releaseNames = () => {
  usedNames = new Set();
};
