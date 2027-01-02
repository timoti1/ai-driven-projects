const SHARP_CHROMATIC = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"];
const FLAT_CHROMATIC = ["A", "Bb", "B", "C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab"];

const FLAT_TONICS = new Set(["F", "BB", "EB", "AB", "DB", "GB"]);
const SHARP_TONICS = new Set(["G", "D", "A", "E", "B", "F#", "FS", "C#", "CS", "G#", "GS", "D#", "DS"]);

const pitchOf = (name) => {
  const base = { A: 0, B: 2, C: 3, D: 5, E: 7, F: 8, G: 10 };
  let p = base[name[0].toUpperCase()];
  for (const acc of name.slice(1)) {
    if (acc === "#" || acc === "S") p += 1;
    else if (acc === "b" || acc === "B" && name.length > 1) p -= 1;
  }
  return ((p % 12) + 12) % 12;
};

export class Scale {
  constructor(tonic) {
    this._tonic = tonic;
    this._flat = FLAT_TONICS.has(tonic.toUpperCase().replace("#", ""));
    this._chromatic = this._flat ? FLAT_CHROMATIC : SHARP_CHROMATIC;
  }

  chromatic() {
    const start = pitchOf(this._tonic);
    const notes = [];
    for (let i = 0; i < 12; i++) {
      notes.push(this._chromatic[(start + i) % 12]);
    }
    return notes;
  }

  interval(pattern) {
    const start = pitchOf(this._tonic);
    const notes = [this._chromatic[start]];
    let p = start;
    for (const iv of pattern) {
      let step;
      if (iv === "M") step = 2;
      else if (iv === "m") step = 1;
      else if (iv === "A") step = 3;
      else throw new Error(`unknown interval: ${iv}`);
      p = (p + step) % 12;
      notes.push(this._chromatic[p]);
    }
    return notes;
  }
}