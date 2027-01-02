const CHROMATIC_SHARP = [
  'C',
  'C#',
  'D',
  'D#',
  'E',
  'F',
  'F#',
  'G',
  'G#',
  'A',
  'A#',
  'B',
];

const CHROMATIC_FLAT = [
  'C',
  'Db',
  'D',
  'Eb',
  'E',
  'F',
  'Gb',
  'G',
  'Ab',
  'A',
  'Bb',
  'B',
];

const INTERVAL_TO_SEMITONE = {
  m: 1,
  M: 2,
  A: 3,
};

function parseTonic(tonic) {
  const raw = String(tonic);
  const letter = raw[0].toUpperCase();
  let accidental = raw.slice(1);
  if (accidental === '♭') accidental = 'b';
  if (accidental === '♯') accidental = '#';
  return { letter, accidental };
}

function rotate(scale, letter) {
  const index = scale.indexOf(letter);
  if (index === -1) return scale.slice();
  return scale.slice(index).concat(scale.slice(0, index));
}

export class Scale {
  constructor(tonic) {
    this.tonic = tonic;
  }

  chromatic() {
    const { letter, accidental } = parseTonic(this.tonic);
    const useFlat = accidental === 'b' || accidental === '♭';
    const scale = useFlat ? CHROMATIC_FLAT : CHROMATIC_SHARP;
    return rotate(scale, letter);
  }

  interval(intervals) {
    const { letter, accidental } = parseTonic(this.tonic);
    const useFlat = accidental === 'b' || accidental === '♭';
    const scale = useFlat ? CHROMATIC_FLAT : CHROMATIC_SHARP;
    const rotated = rotate(scale, letter);
    const result = [rotated[0]];
    let current = 0;
    for (const step of String(intervals)) {
      current += INTERVAL_TO_SEMITONE[step];
      result.push(rotated[current % rotated.length]);
    }
    return result;
  }
}
