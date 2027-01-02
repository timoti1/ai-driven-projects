const NOUNS = [
  "house that Jack built",
  "malt",
  "rat",
  "cat",
  "dog",
  "cow with the crumpled horn",
  "maiden all forlorn",
  "man all tattered and torn",
  "priest all shaven and shorn",
  "rooster that crowed in the morn",
  "farmer sowing his corn",
  "horse and the hound and the horn",
];

const VERBS = [
  "lay in",
  "ate",
  "killed",
  "worried",
  "tossed",
  "milked",
  "kissed",
  "married",
  "woke",
  "kept",
  "belonged to",
];

const verseText = (n) => {
  const lines = ["This is the " + NOUNS[n - 1] + (n === 1 ? "." : "")];
  for (let i = n - 1; i >= 1; i--) {
    lines.push(`that ${VERBS[i - 1]} the ${NOUNS[i - 1]}${i === 1 ? "." : ""}`);
  }
  return lines.join("\n");
};

export class House {
  static verse(n = 1) {
    return verseText(n);
  }

  static verses(start = 1, end = 12) {
    const out = [];
    for (let n = start; n <= end; n++) out.push(verseText(n));
    return out;
  }
}