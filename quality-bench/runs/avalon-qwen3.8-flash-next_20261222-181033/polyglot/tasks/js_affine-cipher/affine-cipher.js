const ALPHABET = 'abcdefghijklmnopqrstuvwxyz';

function normalizeKey(key, extra) {
  if (key && typeof key === 'object') return { a: key.a, b: key.b || 0 };
  return { a: key, b: extra || 0 };
}

function assertCoprime(a) {
  let x = Math.abs(a);
  let y = 26;
  while (y) {
    const t = x % y;
    x = y;
    y = t;
  }
  if (x !== 1) throw new Error('a and m must be coprime');
}

export const encode = (phrase, key, extra) => {
  const { a, b } = normalizeKey(key, extra);
  assertCoprime(a);
  const chars = [];
  for (const raw of String(phrase)) {
    const char = raw.toLowerCase();
    const index = ALPHABET.indexOf(char);
    if (index >= 0) {
      chars.push(ALPHABET[(index * a + b) % 26]);
    } else if (char >= '0' && char <= '9') {
      chars.push(char);
    }
  }
  const text = chars.join('');
  const groups = [];
  for (let index = 0; index < text.length; index += 5) {
    groups.push(text.slice(index, index + 5));
  }
  return groups.join(' ');
};

export const decode = (phrase, key, extra) => {
  const { a, b } = normalizeKey(key, extra);
  assertCoprime(a);
  let inverse = 1;
  while ((a * inverse) % 26 !== 1) inverse += 1;
  const chars = [];
  for (const raw of String(phrase)) {
    const char = raw.toLowerCase();
    const index = ALPHABET.indexOf(char);
    if (index >= 0) {
      chars.push(ALPHABET[(((index - b) * inverse) % 26 + 26) % 26]);
    } else if (char >= '0' && char <= '9') {
      chars.push(char);
    }
  }
  return chars.join('');
};
