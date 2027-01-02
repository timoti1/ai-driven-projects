export const answer = (question) => {
  if (typeof question !== 'string' || !question.startsWith('What is ') || !question.endsWith('?')) throw new Error('syntax error');
  const body = question.slice(8, -1);
  const number = /^[+-]?\d+/;
  const match = body.match(number);
  if (!match) throw new Error('syntax error');
  let value = Number(match[0]);
  let position = match[0].length;
  const operations = {
    plus: (a,b) => a+b, minus: (a,b) => a-b,
    'multiplied by': (a,b) => a*b,
    'divided by': (a,b) => Math.trunc(a/b),
  };
  while (position < body.length) {
    let matched = false;
    for (const [operation, fn] of Object.entries(operations)) {
      const prefix = ` ${operation} `;
      if (body.startsWith(prefix, position)) {
        matched = true; position += prefix.length;
        const operand = body.slice(position).match(number);
        if (!operand) throw new Error('syntax error');
        value = fn(value, Number(operand[0])); position += operand[0].length;
        break;
      }
    }
    if (matched) continue;
    if (/\s+[A-Za-z]/.test(body.slice(position))) throw new Error('unknown operation');
    throw new Error('syntax error');
  }
  return value;
};
