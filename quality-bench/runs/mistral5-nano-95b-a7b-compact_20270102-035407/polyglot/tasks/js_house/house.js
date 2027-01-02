export class House {
  static verse(number) {
    const lines = [
      ['This is the house that Jack built.'],
      ['This is the malt', 'that lay in the house that Jack built.'],
      ['This is the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the man all tattered and torn', 'that kissed the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the priest all shaven and shorn', 'that married the man all tattered and torn', 'that kissed the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the rooster that crowed in the morn', 'that woke the priest all shaven and shorn', 'that married the man all tattered and torn', 'that kissed the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the farmer sowing his corn', 'that kept the rooster that crowed in the morn', 'that woke the priest all shaven and shorn', 'that married the man all tattered and torn', 'that kissed the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
      ['This is the horse and the hound and the horn', 'that belonged to the farmer sowing his corn', 'that kept the rooster that crowed in the morn', 'that woke the priest all shaven and shorn', 'that married the man all tattered and torn', 'that kissed the maiden all forlorn', 'that milked the cow with the crumpled horn', 'that tossed the dog', 'that worried the cat', 'that killed the rat', 'that ate the malt', 'that lay in the house that Jack built.'],
    ];
    if (!Number.isInteger(number) || number < 1 || number > lines.length) throw new Error('invalid verse');
    return lines[number - 1].join('\n');
  }

  static verses(start = 1, end = 12) {
    if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end > 12 || start > end) throw new Error('invalid verse range');
    const result = [];
    for (let n = start; n <= end; n++) result.push(House.verse(n));
    return result.join('\n\n');
  }
}
