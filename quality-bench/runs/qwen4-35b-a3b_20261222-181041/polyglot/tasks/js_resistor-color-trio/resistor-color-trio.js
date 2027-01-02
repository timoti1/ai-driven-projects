const COLORS = {
  black: 0,
  brown: 1,
  red: 2,
  orange: 3,
  yellow: 4,
  green: 5,
  blue: 6,
  violet: 7,
  grey: 8,
  white: 9,
};

export class ResistorColorTrio {
  constructor(colors) {
    this._colors = colors || [];
  }

  label() {
    const values = this._colors.map((c) => {
      const v = COLORS[String(c).toLowerCase()];
      if (v === undefined) throw new Error(`unknown color: ${c}`);
      return v;
    });
    if (values.length !== 3) throw new Error("expected three colors");
    const value = values[0] * 10 + values[1];
    const zeros = values[2];
    let ohms = value;
    for (let i = 0; i < zeros; i++) ohms *= 10;

    let unit = "ohms";
    let n = ohms;
    for (const [prefix, size] of [["giga", 1e9], ["mega", 1e6], ["kilo", 1e3]]) {
      if (n >= size && n % size === 0) {
        n = n / size;
        unit = prefix + "ohms";
        break;
      }
    }
    return `${n} ${unit}`;
  }
}