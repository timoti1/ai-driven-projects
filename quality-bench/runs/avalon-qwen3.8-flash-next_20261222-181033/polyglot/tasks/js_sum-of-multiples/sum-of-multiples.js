export const sum = (first, second) => {
  let factors = Array.isArray(first) ? first : second;
  let limit = Array.isArray(first) ? second : first;

  if (limit === undefined || factors === undefined) {
    throw new Error('Missing arguments');
  }

  const seen = new Set();
  let total = 0;
  for (const raw of factors) {
    const factor = Math.abs(Number(raw));
    if (factor === 0) continue;
    for (let multiple = factor; multiple < limit; multiple += factor) {
      if (!seen.has(multiple)) {
        seen.add(multiple);
        total += multiple;
      }
    }
  }
  return total;
};
