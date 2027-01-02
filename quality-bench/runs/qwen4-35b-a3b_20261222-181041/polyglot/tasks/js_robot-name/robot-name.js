const usedNames = new Set();

const randomName = () => {
  const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  for (let attempt = 0; attempt < 1000; attempt++) {
    const name =
      letters[Math.floor(Math.random() * 26)] +
      letters[Math.floor(Math.random() * 26)] +
      String(Math.floor(Math.random() * 1000)).padStart(3, "0");
    if (!usedNames.has(name)) {
      usedNames.add(name);
      return name;
    }
  }
  throw new Error("no unique name available");
};

export class Robot {
  constructor() {
    this._name = null;
  }

  get name() {
    if (this._name === null || !usedNames.has(this._name)) {
      usedNames.delete(this._name);
      this._name = randomName();
    }
    return this._name;
  }

  static releaseNames() {
    usedNames.clear();
  }
}