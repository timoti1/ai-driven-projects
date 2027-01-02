const ORDINALS = [
  "first", "second", "third", "fourth", "fifth", "sixth", "seventh",
  "eighth", "ninth", "tenth", "eleventh", "twelfth",
];
const NUMBER_WORDS = [
  "no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
  "eleven", "twelve",
];
const GIFTS = [
  "a Partridge in a Pear Tree.",
  "two Turtle Doves,",
  "three French Hens,",
  "four Calling Birds,",
  "five Gold Rings,",
  "six Geese-a-Laying,",
  "seven Swans-a-Swimming,",
  "eight Maids-a-Milking,",
  "nine Ladies Dancing,",
  "ten Lords-a-Leaping,",
  "eleven Pipers Piping,",
  "twelve Drummers Drumming,",
];

const verse = (n) => {
  const gifts = [];
  for (let i = n - 1; i >= 1; i--) gifts.push(GIFTS[i]);
  if (n > 1) gifts.push("and " + GIFTS[0].charAt(0).toLowerCase() + GIFTS[0].slice(1));
  else gifts.push(GIFTS[0]);
  const list = gifts.join(" ");
  return `On the ${ORDINALS[n - 1]} day of Christmas my true love gave to me: ${list}`;
};

export const recite = () => {
  const verses = [];
  for (let n = 1; n <= 12; n++) verses.push(verse(n));
  return verses.join("\n");
};