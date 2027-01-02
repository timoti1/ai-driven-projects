export class House {
  static verse(number) {
    const phrases = [
      'the house that Jack built',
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
    const actions = [
      'that lay in',
      'that ate',
      'that killed',
      'that worried',
      'that tossed',
      'that milked',
      'that kissed',
      'that married',
      'that woke',
      'that kept',
      'that belonged to',
    ];
    const index = number - 1;
    if (index < 0 || index >= phrases.length) throw new Error('Invalid verse');
    const lines = [`This is ${phrases[index]}${index === 0 ? '.' : ''}`];
    for (let level = index - 1; level >= 0; level--) {
      lines.push(`${actions[level]} ${phrases[level]}`);
    }
    return lines.join('\n');
  }

  static verses(start = 1, end = 12) {
    const output = [];
    for (let number = start; number <= end; number++) output.push(this.verse(number));
    return output.join('\n\n');
  }
}
