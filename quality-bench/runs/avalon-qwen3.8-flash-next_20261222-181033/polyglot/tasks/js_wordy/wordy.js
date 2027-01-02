const OP_WORDS = ['plus', 'minus', 'multiplied', 'divided'];

function toNumber(token) {
  if (!/^-?\d+$/.test(token)) return null;
  return parseInt(token, 10);
}

function apply(op, a, b) {
  switch (op) {
    case 'plus':
      return a + b;
    case 'minus':
      return a - b;
    case 'multiplied':
      return a * b;
    default:
      if (b === 0) throw new Error('Division by zero');
      return Math.trunc(a / b);
  }
}

export const answer = (question) => {
  let text = String(question).trim();
  if (text.endsWith('?')) text = text.slice(0, -1).trim();
  let tokens = text.split(/\s+/).filter((token) => token !== '');

  if (tokens.length < 2 || tokens[0] !== 'What' || tokens[1] !== 'is') {
    throw new Error('syntax error');
  }
  tokens = tokens.slice(2);
  if (tokens.length === 0) throw new Error('syntax error');

  let value = toNumber(tokens[0]);
  if (value === null) throw new Error('syntax error');

  let index = 1;
  while (index < tokens.length) {
    const token = tokens[index];
    if (!OP_WORDS.includes(token)) {
      if (token === 'by' || /^-?\d/.test(token)) throw new Error('syntax error');
      if (!/^[A-Za-z]/.test(token)) throw new Error('syntax error');
      throw new Error('unknown operation');
    }
    const op = token;
    index += 1;
    if (op === 'multiplied' || op === 'divided') {
      if (index < tokens.length && tokens[index] === 'by') index += 1;
      else throw new Error('syntax error');
    }
    if (index >= tokens.length) throw new Error('syntax error');
    const operand = toNumber(tokens[index]);
    if (operand === null) {
      if (OP_WORDS.includes(tokens[index]) || tokens[index] === 'by') {
        throw new Error('syntax error');
      }
      throw new Error('unknown operation');
    }
    value = apply(op, value, operand);
    index += 1;
  }
  return value;
};
