export class Song {
  verse(number) {
    const animals = ['fly', 'spider', 'bird', 'cat', 'dog', 'goat', 'cow', 'horse'];
    const index = number - 1;
    if (index < 0 || index >= animals.length) throw new Error('Invalid verse');
    const animal = animals[index];
    const introductions = {
      spider: 'It wriggled and jiggled and tickled inside her.',
      bird: 'How absurd to swallow a bird!',
      cat: 'Imagine that, to swallow a cat!',
      dog: 'What a hog, to swallow a dog!',
      goat: 'Just opened her throat and swallowed a goat!',
      cow: "I don't know how she swallowed a cow!",
      horse: "She's dead, of course!",
    };
    const lines = [`I know an old lady who swallowed a ${animal}.`];
    if (introductions[animal]) lines.push(introductions[animal]);
    if (animal !== 'horse') {
      for (let previous = index - 1; previous >= 0; previous--) {
        const caught = animals[previous + 1];
        const target = animals[previous];
        const description = target === 'spider' ? ' that wriggled and jiggled and tickled inside her' : '';
        lines.push(`She swallowed the ${caught} to catch the ${target}${description}.`);
      }
      lines.push("I don't know why she swallowed the fly. Perhaps she'll die.");
    }
    return lines.join('\n');
  }

  verses(start = 1, end = 8) {
    const output = [];
    for (let number = start; number <= end; number++) output.push(this.verse(number));
    return output.join('\n\n');
  }
}
