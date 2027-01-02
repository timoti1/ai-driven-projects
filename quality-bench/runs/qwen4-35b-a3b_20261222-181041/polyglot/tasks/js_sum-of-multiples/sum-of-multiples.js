//
// This is only a SKELETON file for the 'Sum Of Multiples' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const sum = (...args) => {
  let factors, limit;
  if (Array.isArray(args[0])) {
    factors = args[0];
    limit = args[1];
  } else {
    limit = args[0];
    factors = args.slice(1);
  }
  const seen = new Set();
  for (const factor of factors) {
    if (factor === 0) continue;
    for (let v = factor; v < limit; v += Math.abs(factor)) {
      seen.add(v);
    }
  }
  let total = 0;
  for (const v of seen) total += v;
  return total;
};