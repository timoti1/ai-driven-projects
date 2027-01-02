export class Song {
  verse(number) {
    const animals = ['fly', 'spider', 'bird', 'cat', 'dog', 'goat', 'cow', 'horse'];
    const reactions = [
      "I don't know why she swallowed the fly. Perhaps she'll die.",
      'It wriggled and jiggled and tickled inside her.',
      'How absurd to swallow a bird!',
      'Imagine that, to swallow a cat!',
      'What a hog, to swallow a dog!',
      'Just opened her throat and swallowed a goat!',
      "I don't know how she swallowed a cow!",
      "She's dead, of course!",
    ];
    if (!Number.isInteger(number) || number < 1 || number > animals.length) throw new Error('invalid verse');
    const index = number - 1;
    const lines = [`I know an old lady who swallowed a ${animals[index]}.`, reactions[index]];
    if (index < animals.length - 1) {
      for (let current = index; current > 0; current--) {
        const caught = animals[current - 1];
        const suffix = caught === 'spider' ? ' that wriggled and jiggled and tickled inside her' : '';
        lines.push(`She swallowed the ${animals[current]} to catch the ${caught}${suffix}.`);
      }
      lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
    }
    return lines.join('\n');
  }

  verses(start = 1, end = 8) {
    if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end > 8 || start > end) throw new Error('invalid verse range');
    const result = [];
    for (let number = start; number <= end; number++) result.push(this.verse(number));
    return result.join('\n\n');
  }
}
