export const recite = (initialBottlesCount, takeDownCount) => {
  const verses = [];
  const stop = Math.max(initialBottlesCount - takeDownCount, 0);
  for (let number = initialBottlesCount; number > stop; number--) {
    const noun = number === 1 ? 'bottle' : 'bottles';
    if (number === 1) {
      verses.push('1 bottle of beer on the wall, 1 bottle of beer.\nTake it down and pass it around, no more bottles of beer on the wall.');
    } else {
      const remaining = number - 1;
      const remainingNoun = remaining === 1 ? 'bottle' : 'bottles';
      verses.push(`${number} ${noun} of beer on the wall, ${number} ${noun} of beer.\nTake one down and pass it around, ${remaining} ${remainingNoun} of beer on the wall.`);
    }
  }
  if (takeDownCount >= initialBottlesCount) {
    verses.push('No more bottles of beer on the wall, no more bottles of beer.\nGo to the store and buy some more, 99 bottles of beer on the wall.');
  }
  return verses.join('\n\n');
};
