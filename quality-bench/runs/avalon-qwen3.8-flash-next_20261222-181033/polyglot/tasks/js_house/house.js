const ITEMS = [
  'the house that Jack built.',
  'the malt',
  'the rat',
  'the cat',
  'the dog',
  'the cow with the crumpled horn',
  'the maiden all forlorn',
  'the man all tattered and torn',
  'the priest all shaven and shorn',
  'the rooster that crowed in the morn',
  'the farmer sowing his corn',
  'the horse and the hound and the horn',
];

const ACTIONS = [
  '',
  'lay in',
  'ate',
  'killed',
  'worried',
  'tossed',
  'milked',
  'kissed',
  'married',
  'woke',
  'kept',
  'belonged to',
];

function buildVerse(n) {
  const lines = [`This is ${ITEMS[n - 1]}`];
  for (let index = n - 1; index >= 1; index -= 1) {
    lines.push(`that ${ACTIONS[index]} ${ITEMS[index - 1]}`);
  }
  return lines;
}

export class House {
  static verse(n) {
    return buildVerse(n);
  }

  static verses(start, end) {
    const lines = [];
    for (let n = start; n <= end; n += 1) {
      if (lines.length > 0) {
        lines.push('');
      }
      lines.push(...buildVerse(n));
    }
    return lines;
  }
}
