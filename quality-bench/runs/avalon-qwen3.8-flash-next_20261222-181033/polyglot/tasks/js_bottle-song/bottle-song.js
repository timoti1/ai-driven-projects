const WORDS = [
  'no',
  'one',
  'two',
  'three',
  'four',
  'five',
  'six',
  'seven',
  'eight',
  'nine',
  'ten',
];

function openLine(n) {
  const word = WORDS[n].charAt(0).toUpperCase() + WORDS[n].slice(1);
  const bottles = n === 1 ? 'bottle' : 'bottles';
  return `${word} green ${bottles} hanging on the wall,`;
}

function lastLine(n) {
  const bottles = n === 1 ? 'bottle' : 'bottles';
  return `There'll be ${WORDS[n]} green ${bottles} hanging on the wall.`;
}

function verse(n) {
  return [
    openLine(n),
    openLine(n),
    'And if one green bottle should accidentally fall,',
    lastLine(n - 1),
  ];
}

export const recite = (initialBottlesCount, takeDownCount = 1) => {
  const lines = [];
  for (let n = initialBottlesCount; n > initialBottlesCount - takeDownCount; n -= 1) {
    if (lines.length > 0) lines.push('');
    lines.push(...verse(n));
  }
  return lines;
};
