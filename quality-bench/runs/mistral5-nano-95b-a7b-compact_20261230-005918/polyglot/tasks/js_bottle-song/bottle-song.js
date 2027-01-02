export const recite = (initialBottlesCount, takeDownCount) => {
  const words = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  const verses = [];
  const stop = Math.max(initialBottlesCount - takeDownCount, 0);
  for (let number = initialBottlesCount; number > stop; number--) {
    const word = words[number];
    const noun = number === 1 ? 'bottle' : 'bottles';
    const remaining = number - 1;
    const remainingWord = words[remaining];
    const remainingNoun = remaining === 1 ? 'bottle' : 'bottles';
    const caption = word[0].toUpperCase() + word.slice(1);
    verses.push(`${caption} green ${noun} hanging on the wall,\n${caption} green ${noun} hanging on the wall,\nAnd if one green bottle should accidentally fall,\nThere'll be ${remainingWord} green ${remainingNoun} hanging on the wall.`);
  }
  return verses.join('\n\n');
};
