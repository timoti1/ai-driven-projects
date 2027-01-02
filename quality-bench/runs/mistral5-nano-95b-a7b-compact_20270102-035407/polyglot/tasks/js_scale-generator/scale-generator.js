export class Scale {
  constructor(tonic) {
    this.tonic = tonic;
    this.flat = tonic.includes('♭') || tonic.slice(1).includes('b') || ['F','B♭','E♭','A♭','D♭','G♭','d','g','c','f','b♭','e♭'].includes(tonic);
    const normalized = tonic.replace('#', '♯').replace('b', '♭');
    const pitches = { C:0, 'C♯':1, 'D♭':1, D:2, 'D♯':3, 'E♭':3, E:4, F:5, 'F♯':6, 'G♭':6, G:7, 'G♯':8, 'A♭':8, A:9, 'A♯':10, 'B♭':10, B:11 };
    const upper = normalized[0].toUpperCase() + normalized.slice(1);
    if (!(normalized in pitches) && !(upper in pitches)) throw new Error('invalid tonic');
    this.pitch = pitches[normalized] ?? pitches[upper];
  }
  note(pitch) {
    const sharp = ['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'];
    const flat = ['C','D♭','D','E♭','E','F','G♭','G','A♭','A','B♭','B'];
    return (this.flat ? flat : sharp)[((pitch % 12) + 12) % 12];
  }
  chromatic() { return Array.from({ length: 12 }, (_, i) => this.note(this.pitch + i)); }
  interval(intervals) {
    let pitch = this.pitch;
    const result = [this.note(pitch)];
    for (const interval of intervals) {
      if (!'MmA'.includes(interval)) throw new Error('invalid interval');
      pitch += { m: 1, M: 2, A: 3 }[interval];
      result.push(this.note(pitch));
    }
    return result;
  }
}
