const ONES = [
  "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
  "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
  "seventeen", "eighteen", "nineteen",
];
const TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"];
const SCALES = ["", " thousand", " million", " billion", " trillion"];

const underThousand = (n) => {
  if (n < 20) return ONES[n];
  if (n < 100) {
    const t = Math.floor(n / 10);
    const o = n % 10;
    return TENS[t] + (o ? "-" + ONES[o] : "");
  }
  const h = Math.floor(n / 100);
  const rest = n % 100;
  return ONES[h] + " hundred" + (rest ? " " + underThousand(rest) : "");
};

const chunk = (n, scaleIndex) => {
  if (n === 0) return "";
  const words = underThousand(n);
  return scaleIndex > 0 ? words + SCALES[scaleIndex] : words;
};

export const say = (n) => {
  if (!Number.isInteger(n) || n < 0 || n > 999999999999) {
    throw new Error(`${n} is out of range`);
  }
  if (n === 0) return "zero";

  const chunks = [];
  let rest = n;
  let scaleIndex = 0;
  while (rest > 0) {
    chunks.push({ value: rest % 1000, scale: scaleIndex });
    rest = Math.floor(rest / 1000);
    scaleIndex++;
  }

  const parts = [];
  for (let i = chunks.length - 1; i >= 0; i--) {
    const { value, scale } = chunks[i];
    if (value === 0) continue;
    parts.push(chunk(value, scale));
  }
  return parts.join(" ");
};