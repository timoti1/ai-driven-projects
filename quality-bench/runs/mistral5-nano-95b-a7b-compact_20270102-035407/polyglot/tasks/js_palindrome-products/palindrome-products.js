export class Palindromes {
  static generate(min, max) {
    let smallest = null;
    let largest = null;
    for (let a = min; a <= max; a++) {
      for (let b = a; b <= max; b++) {
        const product = a * b;
        const text = String(product);
        if (text !== [...text].reverse().join('')) continue;
        const factors = [a, b];
        if (smallest === null || product < smallest.product) smallest = { product, factors: [factors] };
        else if (product === smallest.product) smallest.factors.push(factors);
        if (largest === null || product > largest.product) largest = { product, factors: [factors] };
        else if (product === largest.product) largest.factors.push(factors);
      }
    }
    return { smallest, largest };
  }
}
