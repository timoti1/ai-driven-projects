const ordinals = [
  'first', 'second', 'third', 'fourth', 'fifth', 'sixth',
  'seventh', 'eighth', 'ninth', 'tenth', 'eleventh', 'twelfth',
];
const gifts = [
  'a Partridge in a Pear Tree',
  'two Turtle Doves',
  'three French Hens',
  'four Calling Birds',
  'five Gold Rings',
  'six Geese-a-Laying',
  'seven Swans-a-Swimming',
  'eight Maids-a-Milking',
  'nine Ladies Dancing',
  'ten Lords-a-Leaping',
  'eleven Pipers Piping',
  'twelve Drummers Drumming',
];

function verse(day) {
  const selected = gifts.slice(0, day).reverse();
  let present;
  if (selected.length === 1) present = selected[0];
  else present = `${selected.slice(0, -1).join(', ')}, and ${selected[selected.length - 1]}`;
  return `On the ${ordinals[day - 1]} day of Christmas my true love gave to me: ${present}.`;
}

export const recite = (start = 1, end = 12) => {
  if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end > 12 || start > end) {
    throw new Error('Invalid verse range');
  }
  const verses = [];
  for (let day = start; day <= end; day++) verses.push(verse(day));
  return verses.join('\n\n');
};
