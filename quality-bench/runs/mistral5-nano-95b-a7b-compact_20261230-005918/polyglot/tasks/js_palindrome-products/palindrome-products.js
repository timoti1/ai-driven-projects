export class Palindromes {
  static generate(minOrRange, max) {
    let minimum;
    let maximum;
    if (Array.isArray(minOrRange)) [minimum, maximum] = minOrRange;
    else if (typeof minOrRange === 'object') {
      minimum = minOrRange.min ?? minOrRange.minimum;
      maximum = minOrRange.max ?? minOrRange.maximum;
    } else [minimum, maximum] = [minOrRange, max];
    if (!Number.isInteger(minimum) || !Number.isInteger(maximum) || minimum > maximum) {
      throw new Error('Invalid range');
    }
    const products = new Map();
    for (let left = minimum; left <= maximum; left++) {
      for (let right = left; right <= maximum; right++) {
        const product = left * right;
        const text = String(product);
        if (text !== [...text].reverse().join('')) continue;
        if (!products.has(product)) products.set(product, []);
        products.get(product).push([left, right]);
      }
    }
    if (!products.size) return { smallest: null, largest: null };
    const values = [...products.keys()];
    const smallest = Math.min(...values);
    const largest = Math.max(...values);
    return {
      smallest: { value: smallest, factors: products.get(smallest) },
      largest: { value: largest, factors: products.get(largest) },
    };
  }
}
