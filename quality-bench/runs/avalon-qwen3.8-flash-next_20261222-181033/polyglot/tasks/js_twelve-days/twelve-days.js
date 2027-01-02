const ORDINALS = [
  'first',
  'second',
  'third',
  'fourth',
  'fifth',
  'sixth',
  'seventh',
  'eighth',
  'ninth',
  'tenth',
  'eleventh',
  'twelfth',
];

const GIFTS = [
  'a Partridge in a Pear Tree.',
  'two Turtle Doves, ',
  'three French Hens, ',
  'four Calling Birds, ',
  'five Gold Rings, ',
  'six Geese-a-Laying, ',
  'seven Swans-a-Swimming, ',
  'eight Maids-a-Milking, ',
  'nine Ladies Dancing, ',
  'ten Lords-a-Leaping, ',
  'eleven Pipers Piping, ',
  'twelve Drummers Drumming, ',
];

function verse(n) {
  let gifts = '';
  for (let index = n - 1; index >= 1; index -= 1) {
    gifts += GIFTS[index];
  }
  if (n > 1) gifts += 'and a Partridge in a Pear Tree.';
  else gifts += GIFTS[0];
  return `On the ${ORDINALS[n - 1]} day of Christmas my true love gave to me: ${gifts}`;
}

export const recite = (startVerse = 1, endVerse = startVerse) => {
  const lines = [];
  for (let n = startVerse; n <= endVerse; n += 1) {
    if (lines.length > 0) lines.push('');
    lines.push(verse(n));
  }
  return lines;
};
