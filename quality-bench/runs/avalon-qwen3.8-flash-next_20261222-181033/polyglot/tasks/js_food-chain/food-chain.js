const ANIMALS = [
  'fly',
  'spider',
  'bird',
  'cat',
  'dog',
  'goat',
  'cow',
  'horse',
];

const SECOND_LINE = {
  fly: '',
  spider: 'It wriggled and jiggled and tickled inside her.',
  bird: 'How absurd to swallow a bird!',
  cat: 'Imagine that, to swallow a cat!',
  dog: 'What a hog, to swallow a dog!',
  goat: 'Just opened her throat and swallowed a goat!',
  cow: "I don't know how she swallowed a cow!",
  horse: "She's dead, of course!",
};

const SPIDER_TAIL = ' that wriggled and jiggled and tickled inside her';

export class Song {
  verse(number) {
    const animal = ANIMALS[number - 1];
    const lines = [`I know an old lady who swallowed a ${animal}.`];
    if (SECOND_LINE[animal]) lines.push(SECOND_LINE[animal]);
    if (animal !== 'horse') {
      for (let index = number - 1; index > 0; index -= 1) {
        const swallower = ANIMALS[index];
        const prey = ANIMALS[index - 1];
        const suffix = prey === 'spider' ? SPIDER_TAIL : '';
        lines.push(
          `She swallowed the ${swallower} to catch the ${prey}${suffix}.`,
        );
      }
      lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
    }
    return `${lines.join('\n')}\n`;
  }

  verses(start, end) {
    const parts = [];
    for (let number = start; number <= end; number += 1) {
      parts.push(this.verse(number));
    }
    return `${parts.join('\n')}\n`;
  }
}
