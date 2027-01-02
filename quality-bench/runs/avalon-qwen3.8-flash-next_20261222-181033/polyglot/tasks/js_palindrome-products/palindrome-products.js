function isPalindrome(n) {
  const s = String(n);
  return s === s.split('').reverse().join('');
}

export class Palindromes {
  static generate({ maxFactor, minFactor = undefined } = {}) {
    const min = minFactor === undefined || minFactor === null ? 1 : minFactor;
    const byValue = new Map();

    for (let a = min; a <= maxFactor; a += 1) {
      for (let b = a; b <= maxFactor; b += 1) {
        const product = a * b;
        if (!isPalindrome(product)) continue;
        if (!byValue.has(product)) byValue.set(product, []);
        byValue.get(product).push([a, b]);
      }
    }

    const values = Array.from(byValue.keys());
    if (values.length === 0) {
      return {
        smallest: { value: null, factors: [] },
        largest: { value: null, factors: [] },
      };
    }

    const smallestValue = Math.min(...values);
    const largestValue = Math.max(...values);
    const sortPairs = (pairs) =>
      pairs
        .map((pair) => pair.slice())
        .sort((x, y) => x[0] - y[0] || x[1] - y[1]);

    return {
      smallest: { value: smallestValue, factors: sortPairs(byValue.get(smallestValue)) },
      largest: { value: largestValue, factors: sortPairs(byValue.get(largestValue)) },
    };
  }
}
