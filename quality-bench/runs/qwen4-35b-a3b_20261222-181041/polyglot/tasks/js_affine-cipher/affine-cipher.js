const M = 26;

const gcd = (a, b) => (b === 0 ? a : gcd(b, a % b));

const validate = (a, b) => {
  if (gcd(a, M) !== 1) {
    throw new Error(`a and m must be coprime. gcd(${a}, ${M}) = ${gcd(a, M)}`);
  }
  void b;
};

const isLetter = (ch) => /[a-zA-Z]/.test(ch);

export const encode = (phrase, key) => {
  validate(key.a, key.b);
  const letters = phrase.split('').filter(isLetter);
  let out = '';
  for (const ch of letters) {
    const i = ch.toLowerCase().charCodeAt(0) - 97;
    const j = (key.a * i + key.b) % M;
    out += String.fromCharCode(97 + j);
  }
  let result = '';
  for (let i = 0; i < out.length; i += 5) {
    if (i > 0) result += ' ';
    result += out.slice(i, i + 5);
  }
  return result;
};

export const decode = (phrase, key) => {
  validate(key.a, key.b);
  const letters = phrase.split('').filter(isLetter).map((c) => c.toLowerCase());
  const aInv = (() => {
    for (let i = 1; i < M; i++) {
      if ((key.a * i) % M === 1) return i;
    }
    return 1;
  })();
  let out = '';
  for (const ch of letters) {
    const i = ch.charCodeAt(0) - 97;
    const j = ((aInv * (i - key.b)) % M + M) % M;
    out += String.fromCharCode(97 + j);
  }
  let result = '';
  for (let i = 0; i < out.length; i += 5) {
    if (i > 0) result += ' ';
    result += out.slice(i, i + 5);
  }
  return result;
};