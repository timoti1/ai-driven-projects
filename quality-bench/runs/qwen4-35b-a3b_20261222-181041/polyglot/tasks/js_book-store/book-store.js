//
// This is only a SKELETON file for the 'BookStore' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

export const cost = (books) => {
  const counts = [0, 0, 0, 0, 0];
  for (const book of books) {
    counts[book - 1] += 1;
  }

  const priceFor = (groupSize) => {
    const discounts = [1.0, 0.95, 0.9, 0.8, 0.75];
    return 8 * groupSize * discounts[groupSize - 1];
  };

  let total = 0;
  while (counts.some((c) => c > 0)) {
    let best = 0;
    let bestPrice = 0;
    for (let size = 5; size >= 1; size--) {
      const available = counts.filter((c) => c > 0).length;
      if (size > available) continue;
      const price = priceFor(size);
      if (price > bestPrice + 1e-9) {
        bestPrice = price;
        best = size;
      }
    }
    if (best === 0) break;
    for (let i = 0; i < 5; i++) {
      if (counts[i] > 0) {
        counts[i] -= 1;
        best -= 1;
        if (best === 0) break;
      }
    }
    total += bestPrice;
  }
  return total;
};