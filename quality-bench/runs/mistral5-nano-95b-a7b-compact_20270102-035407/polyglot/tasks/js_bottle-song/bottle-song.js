export const recite = (initialBottlesCount, takeDownCount = 1) => {
  if (!Number.isInteger(initialBottlesCount) || !Number.isInteger(takeDownCount)
      || initialBottlesCount < 1 || initialBottlesCount > 10
      || takeDownCount < 1 || initialBottlesCount - takeDownCount + 1 < 1) {
    throw new Error('invalid verse range');
  }
  const words = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'Ten'];
  const bottles = n => `${words[n]} green bottle${n === 1 ? '' : 's'}`;
  const verses = [];
  for (let n = initialBottlesCount; n > initialBottlesCount - takeDownCount; n--) {
    const line = bottles(n);
    const capitalized = line[0].toUpperCase() + line.slice(1);
    verses.push(`${capitalized} hanging on the wall,\n${capitalized} hanging on the wall,\nAnd if one green bottle should accidentally fall,\nThere'll be ${bottles(n - 1)} hanging on the wall.`);
  }
  return verses.join('\n\n');
};
