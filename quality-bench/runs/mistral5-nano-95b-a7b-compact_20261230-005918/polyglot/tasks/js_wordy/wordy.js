export const answer = (question) => {
  if (typeof question !== 'string' || !question.startsWith('What is ') || !question.endsWith('?')) {
    throw new Error('Not a math question');
  }
  const body = question.slice(8, -1);
  const match = body.match(/^(-?\d+)((?: (?:plus|minus|multiplied by|divided by) -?\d+)*)$/);
  if (!match) throw new Error('Invalid math question');
  let value = Number(match[1]);
  if (!Number.isSafeInteger(value)) throw new Error('Number is too large');
  const operations = match[2];
  const expression = / (plus|minus|multiplied by|divided by) (-?\d+)/g;
  let operationMatch;
  while ((operationMatch = expression.exec(operations)) !== null) {
    const operand = Number(operationMatch[2]);
    if (!Number.isSafeInteger(operand)) throw new Error('Number is too large');
    switch (operationMatch[1]) {
      case 'plus': value += operand; break;
      case 'minus': value -= operand; break;
      case 'multiplied by': value *= operand; break;
      case 'divided by':
        if (operand === 0) throw new Error('Division by zero');
        value = Math.trunc(value / operand);
        break;
    }
    if (!Number.isSafeInteger(value)) throw new Error('Result is too large');
  }
  return value;
};
