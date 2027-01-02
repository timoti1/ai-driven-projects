const isPalindrome = (n) => {
  const s = String(n);
  return s === [...s].reverse().join("");
};

export class Palindromes {
  static generate(min = 1, max = 999999999999) {
    let smallest = null;
    let largest = null;

    for (let a = min; a <= max; a++) {
      for (let b = a; b <= max; b++) {
        const product = a * b;
        if (!isPalindrome(product)) continue;
        if (smallest === null || product < smallest.value) {
          smallest = { value: product, factors: [[a, b]] };
        } else if (product === smallest.value) {
          smallest.factors.push([a, b]);
        }
        if (largest === null || product > largest.value) {
          largest = { value: product, factors: [[a, b]] };
        } else if (product === largest.value) {
          largest.factors.push([a, b]);
        }
      }
    }

    return { smallest, largest };
  }
}