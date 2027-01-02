const below20 = [
  'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine',
  'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen',
  'seventeen', 'eighteen', 'nineteen',
];
const tens = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];

function below100(number) {
  if (number < 20) return below20[number];
  const ten = Math.floor(number / 10);
  const one = number % 10;
  return one === 0 ? tens[ten] : `${tens[ten]}-${below20[one]}`;
}

function below1000(number) {
  if (number < 100) return below100(number);
  const hundred = Math.floor(number / 100);
  const rest = number % 100;
  return rest === 0 ? `${below20[hundred]} hundred` : `${below20[hundred]} hundred ${below100(rest)}`;
}

export const say = (number) => {
  if (!Number.isSafeInteger(number) || number < 0 || number > 999_999_999_999) {
    throw new Error('Number must be an integer from 0 to 999,999,999,999');
  }
  if (number === 0) return 'zero';
  const chunks = [];
  let remaining = number;
  while (remaining > 0) {
    chunks.push(remaining % 1000);
    remaining = Math.floor(remaining / 1000);
  }
  const scales = ['', 'thousand', 'million', 'billion'];
  const words = [];
  for (let index = chunks.length - 1; index >= 0; index--) {
    if (chunks[index] !== 0) {
      const chunk = below1000(chunks[index]);
      words.push(scales[index] ? `${chunk} ${scales[index]}` : chunk);
    }
  }
  return words.join(' ');
};
