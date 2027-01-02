const NAMES = [
  "No more", "One", "Two", "Three", "Four", "Five", "Six", "Seven",
  "Eight", "Nine", "Ten",
];

const bottles = (n) => {
  const idx = ((n % 11) + 11) % 11;
  const name = NAMES[idx];
  const plural = n === 1 ? "bottle" : "bottles";
  return [`${name} green ${plural}`, `${name.toLowerCase()} green ${plural}`];
};

const verse = (n) => {
  const [cur] = bottles(n);
  const [, nxt] = bottles(n - 1);
  return [
    `${cur} hanging on the wall,`,
    `${cur} hanging on the wall,`,
    "And if one green bottle should accidentally fall,",
    `There'll be ${nxt} hanging on the wall.`,
  ].join("\n");
};

export const recite = (initialBottlesCount, takeDownCount) => {
  const verses = [];
  for (let n = initialBottlesCount; n > initialBottlesCount - takeDownCount; n--) {
    verses.push(verse(n));
  }
  return verses;
};