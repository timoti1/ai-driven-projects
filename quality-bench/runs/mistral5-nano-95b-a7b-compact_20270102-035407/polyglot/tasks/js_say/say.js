export const say = (n) => {
  if (!Number.isInteger(n) || n < 0 || n > 999999999999) throw new Error('number out of range');
  if (n === 0) return 'zero';
  const below20 = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen'];
  const tens = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety'];
  const under100 = number => {
    if (number < 20) return below20[number];
    const ten = Math.floor(number / 10);
    const rest = number % 10;
    return tens[ten] + (rest ? `-${below20[rest]}` : '');
  };
  const under1000 = number => {
    const hundred = Math.floor(number / 100);
    const rest = number % 100;
    return (hundred ? `${below20[hundred]} hundred` : '') + (rest ? (hundred ? ' ' : '') + under100(rest) : '');
  };
  const chunks = [
    [1000000000, 'billion'], [1000000, 'million'], [1000, 'thousand'], [1, ''],
  ];
  const words = [];
  let remaining = n;
  for (const [size, scale] of chunks) {
    const chunk = Math.floor(remaining / size);
    remaining %= size;
    if (chunk) words.push(under1000(chunk) + (scale ? ` ${scale}` : ''));
  }
  return words.join(' ');
};
