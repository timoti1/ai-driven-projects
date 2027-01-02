const bottles = (n) => {
  if (n === 0) return ["no more bottles", "No more bottles"];
  if (n === 1) return ["1 bottle", "1 bottle"];
  return [`${n} bottles`, `${n} bottles`];
};

const verse = (n) => {
  const [num] = bottles(n);
  const lines = [`${num === "no more bottles" ? "No more bottles" : num} of beer on the wall, ${num} of beer.`];
  if (n === 1) {
    lines.push("Take it down and pass it around, no more bottles of beer on the wall.");
  } else if (n === 0) {
    lines.push("Go to the store and buy some more, 99 bottles of beer on the wall.");
  } else {
    const [, nextCap] = bottles(n - 1);
    lines.push(`Take one down and pass it around, ${nextCap === "no more bottles" ? "no more bottles" : nextCap} of beer on the wall.`);
  }
  return lines.join("\n");
};

export const recite = (initialBottlesCount, takeDownCount) => {
  const verses = [];
  for (let n = initialBottlesCount; n > initialBottlesCount - takeDownCount; n--) {
    verses.push(verse(n));
  }
  return verses;
};