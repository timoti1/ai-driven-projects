const VOWELS = 'aeiou';

function translateWord(word) {
  if (word.startsWith('xr') || word.startsWith('yt') || VOWELS.includes(word[0])) {
    return `${word}ay`;
  }
  let index = 0;
  while (index < word.length) {
    const char = word[index];
    if (VOWELS.includes(char)) {
      if (char === 'u' && index > 0 && word[index - 1] === 'q') index += 1;
      break;
    }
    if (char === 'y' && index > 0) break;
    index += 1;
  }
  return `${word.slice(index)}${word.slice(0, index)}ay`;
}

export const translate = (text) =>
  String(text)
    .split(/\s+/)
    .filter((word) => word !== '')
    .map(translateWord)
    .join(' ');
