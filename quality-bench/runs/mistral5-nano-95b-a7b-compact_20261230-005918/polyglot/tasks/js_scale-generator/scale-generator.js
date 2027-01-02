const sharpNotes = ['A', 'A♯', 'B', 'C', 'C♯', 'D', 'D♯', 'E', 'F', 'F♯', 'G', 'G♯'];
const flatNotes = ['A', 'B♭', 'B', 'C', 'D♭', 'D', 'E♭', 'E', 'F', 'G♭', 'G', 'A♭'];
const sharpTonics = new Set(['G', 'D', 'A', 'E', 'B', 'F♯', 'e', 'b', 'f♯', 'c♯', 'g♯', 'd♯']);
const flatTonics = new Set(['F', 'B♭', 'E♭', 'A♭', 'D♭', 'G♭', 'd', 'g', 'c', 'f', 'b♭', 'e♭']);

export class Scale {
  constructor(tonic) {
    const normalized = tonic.length > 0 ? tonic[0].toUpperCase() + tonic.slice(1) : tonic;
    const flats = flatTonics.has(tonic);
    if (!flats && !sharpTonics.has(tonic) && tonic !== 'C' && tonic !== 'a') {
      throw new Error('Unknown tonic');
    }
    this.tonic = normalized;
    this.notes = flats ? flatNotes : sharpNotes;
  }

  chromatic() {
    const start = this.notes.indexOf(this.tonic);
    if (start < 0) throw new Error('Tonic is not in the selected chromatic scale');
    return this.notes.slice(start).concat(this.notes.slice(0, start));
  }

  interval(intervals) {
    const pattern = typeof intervals === 'string' ? [...intervals] : [...intervals];
    const scale = this.chromatic();
    const result = [this.tonic];
    let index = 0;
    for (const interval of pattern) {
      const step = interval === 'M' ? 2 : interval === 'm' ? 1 : interval === 'A' ? 3 : null;
      if (step === null) throw new Error('Invalid interval');
      index = (index + step) % 12;
      result.push(scale[index]);
    }
    return result;
  }
}
