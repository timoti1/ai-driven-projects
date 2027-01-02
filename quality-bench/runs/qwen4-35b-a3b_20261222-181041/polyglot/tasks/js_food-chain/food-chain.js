const ANIMALS = ["fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"];

const REACTIONS = {
  spider: "It wriggled and jiggled and tickled inside her.",
  bird: "How absurd to swallow a bird!",
  cat: "Imagine that, to swallow a cat!",
  dog: "What a hog, to swallow a dog!",
  goat: "Just opened her throat and swallowed a goat!",
  cow: "I don't know how she swallowed a cow!",
  horse: "She's dead, of course!",
};

const verseText = (n) => {
  const animal = ANIMALS[n - 1];
  const lines = [`I know an old lady who swallowed a ${animal}.`];
  if (animal === "horse") {
    lines.push(REACTIONS.horse);
    return lines.join("\n");
  }
  if (animal === "fly") {
    lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
    return lines.join("\n");
  }
  lines.push(REACTIONS[animal]);
  for (let i = n - 1; i > 0; i--) {
    const big = ANIMALS[i];
    const small = ANIMALS[i - 1];
    if (small === "spider") {
      lines.push(`She swallowed the ${big} to catch the spider that wriggled and jiggled and tickled inside her.`);
    } else {
      lines.push(`She swallowed the ${big} to catch the ${small}.`);
    }
  }
  lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
  return lines.join("\n");
};

export class Song {
  verse(n) {
    return verseText(n);
  }

  verses(start, end) {
    const out = [];
    for (let n = start; n <= end; n++) out.push(verseText(n));
    return out;
  }
}