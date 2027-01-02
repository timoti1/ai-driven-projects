export const recite = (initialBottlesCount, takeDownCount = 1) => {
  if (!Number.isInteger(initialBottlesCount) || !Number.isInteger(takeDownCount)
      || initialBottlesCount < 1 || initialBottlesCount > 99
      || takeDownCount < 1 || initialBottlesCount - takeDownCount + 1 < 1) {
    throw new Error('invalid verse range');
  }
  const bottles = n => n === 0 ? 'no more bottles of beer'
    : `${n} bottle${n === 1 ? '' : 's'} of beer`;
  const verses = [];
  for (let n = initialBottlesCount; n > initialBottlesCount - takeDownCount; n--) {
    const action = n === 1 ? 'Take it down' : 'Take one down';
    const first = bottles(n);
    verses.push(`${first[0].toUpperCase()}${first.slice(1)} on the wall, ${first}.\n${action} and pass it around, ${bottles(n - 1)} on the wall.`);
  }
  verses.push('No more bottles of beer on the wall, no more bottles of beer.\nGo to the store and buy some more, 99 bottles of beer on the wall.');
  return verses.join('\n\n');
};
