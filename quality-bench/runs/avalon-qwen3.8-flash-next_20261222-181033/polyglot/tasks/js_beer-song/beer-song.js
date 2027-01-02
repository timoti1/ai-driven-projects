function bottleWord(n) {
  if (n === 0) return 'no more bottles';
  if (n === 1) return '1 bottle';
  return `${n} bottles`;
}

function verse(n) {
  if (n === 0) {
    return [
      'No more bottles of beer on the wall, no more bottles of beer.',
      'Go to the store and buy some more, 99 bottles of beer on the wall.',
    ];
  }
  if (n === 1) {
    return [
      '1 bottle of beer on the wall, 1 bottle of beer.',
      'Take it down and pass it around, no more bottles of beer on the wall.',
    ];
  }
  return [
    `${n} bottles of beer on the wall, ${n} bottles of beer.`,
    `Take one down and pass it around, ${bottleWord(n - 1)} of beer on the wall.`,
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
