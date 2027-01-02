const ONES = [
  'zero',
  'one',
  'two',
  'three',
  'four',
  'five',
  'six',
  'seven',
  'eight',
  'nine',
  'ten',
  'eleven',
  'twelve',
  'thirteen',
  'fourteen',
  'fifteen',
  'sixteen',
  'seventeen',
  'eighteen',
  'nineteen',
];

const TENS = [
  '',
  '',
  'twenty',
  'thirty',
  'forty',
  'fifty',
  'sixty',
  'seventy',
  'eighty',
  'ninety',
];

function below1000(n) {
  const parts = [];
  const hundreds = Math.floor(n / 100);
  const rest = n % 100;
  if (hundreds > 0) {
    parts.push(`${ONES[hundreds]} hundred`);
  }
  if (rest > 0) {
    if (rest < 20) parts.push(ONES[rest]);
    else {
      const tens = TENS[Math.floor(rest / 10)];
      const ones = rest % 10;
      parts.push(ones > 0 ? `${tens}-${ONES[ones]}` : tens);
    }
  }
  return parts.join(' ');
}

export const say = (n) => {
  if (typeof n !== 'number' || !Number.isInteger(n)) {
    throw new Error('input must be an integer');
  }
  if (n < 0) throw new Error('must be non-negative');
  if (n >= 1000000000000) throw new Error('must be less than one trillion');
  if (n === 0) return 'zero';

  const scales = [
    [1000000000, 'billion'],
    [1000000, 'million'],
    [1000, 'thousand'],
  ];

  const parts = [];
  let remaining = n;
  for (const [value, name] of scales) {
    const count = Math.floor(remaining / value);
    if (count > 0) {
      parts.push(`${below1000(count)} ${name}`);
      remaining %= value;
    }
  }
  if (remaining > 0) parts.push(below1000(remaining));
  return parts.join(' ');
};
