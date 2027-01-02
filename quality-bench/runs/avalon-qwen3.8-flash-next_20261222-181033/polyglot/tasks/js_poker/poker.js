const RANKS = {
  2: 2,
  3: 3,
  4: 4,
  5: 5,
  6: 6,
  7: 7,
  8: 8,
  9: 9,
  10: 10,
  T: 10,
  J: 11,
  Q: 12,
  K: 13,
  A: 14,
};

function parse(hand) {
  const cards = String(hand).trim().split(/\s+/);
  if (cards.length !== 5 || cards.some((card) => card.length < 2)) {
    throw new Error('Incorrect hand: not 5 cards');
  }
  return cards.map((card) => {
    const rank = card.slice(0, -1).toUpperCase();
    const suit = card.slice(-1);
    if (!(rank in RANKS)) throw new Error('Invalid rank');
    return { rank: RANKS[rank], suit };
  });
}

function score(hand) {
  const cards = parse(hand);
  const ranks = cards.map((card) => card.rank).sort((a, b) => b - a);
  const suits = cards.map((card) => card.suit);
  const flush = suits.every((suit) => suit === suits[0]);
  const unique = Array.from(new Set(ranks)).sort((a, b) => b - a);

  let straight = false;
  let straightHigh = null;
  if (unique.length === 5) {
    if (unique[0] - unique[4] === 4) {
      straight = true;
      straightHigh = unique[0];
    } else if (unique.join(',') === '14,5,4,3,2') {
      straight = true;
      straightHigh = 5;
    }
  }

  const counts = new Map();
  for (const rank of ranks) counts.set(rank, (counts.get(rank) || 0) + 1);
  const groups = Array.from(counts.entries())
    .map(([rank, count]) => [count, rank])
    .sort((a, b) => b[0] - a[0] || b[1] - a[1]);

  if (straight && flush) return [8, straightHigh];
  if (groups[0][0] === 4) return [7, groups[0][1], groups[1][1]];
  if (groups[0][0] === 3 && groups[1][0] === 2) {
    return [6, groups[0][1], groups[1][1]];
  }
  if (flush) return [5, ...ranks];
  if (straight) return [4, straightHigh];
  if (groups[0][0] === 3) return [3, groups[0][1], ...groups.slice(1).map((g) => g[1])];
  if (groups[0][0] === 2 && groups[1][0] === 2) {
    return [2, groups[0][1], groups[1][1], groups[2][1]];
  }
  if (groups[0][0] === 2) {
    return [1, groups[0][1], ...groups.slice(1).map((g) => g[1])];
  }
  return [0, ...ranks];
}

function compare(left, right) {
  for (let index = 0; index < Math.max(left.length, right.length); index += 1) {
    const a = left[index] === undefined ? -1 : left[index];
    const b = right[index] === undefined ? -1 : right[index];
    if (a !== b) return a - b;
  }
  return 0;
}

export const bestHands = (hands) => {
  const scored = hands.map((hand) => ({ hand, value: score(hand) }));
  let best = null;
  for (const entry of scored) {
    if (best === null || compare(entry.value, best) > 0) best = entry.value;
  }
  return scored.filter((entry) => compare(entry.value, best) === 0).map((entry) => entry.hand);
};
