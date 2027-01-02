export class Binary {
  constructor(str) {
    this._str = str;
  }

  toDecimal() {
    const s = this._str;
    if (typeof s !== "string" || s.length === 0 || /[^01]/.test(s)) {
      throw new Error("invalid binary");
    }
    let value = 0;
    for (const ch of s) {
      value = value * 2 + (ch === "1" ? 1 : 0);
    }
    return value;
  }
}