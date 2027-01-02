//
// This is only a SKELETON file for the 'Poker' exercise. It's been provided as a
// convenience to get you started writing code faster.
//

const parseCard = (card) => {
  const match = card.trim().match(/^(\d{1,2}|[A-JQK])([SHDC])$/i);
  if (!match) throw new Error(`Bad card: ${card}`);
  let rank;
  const rankChar = match[1].toUpperCase();
  if (rankChar === 'A') rank = 14;
  else if (rankChar === 'K') rank = 13;
  else if (rankChar === 'Q') rank = 12;
  else if (rankChar === 'J') rank = 11;
  else rank = parseInt(rankChar, 10);
  return { rank, suit: match[2].toUpperCase() };
};

const evaluate = (hand) => {
  const cards = hand.trim().split(/\s+/).map(parseCard);
  if (cards.length !== 5) throw new Error('Hand must have five cards.');
  const ranks = cards.map((c) => c.rank).sort((a, b) => a - b);
  const counts = new Map();
  for (const r of ranks) counts.set(r, (counts.get(r) || 0) + 1);
  const groups = [...counts.entries()].sort((a, b) => b[1] - a[1] || b[0] - a[0]);

  const isFlush = cards.every((c) => c.suit === cards[0].suit);
  const isStraight =
    (ranks[4] - ranks[0] === 4 && new Set(ranks).size === 5) ||
    (ranks[0] === 2 && ranks[1] === 3 && ranks[2] === 4 && ranks[3] === 5 && ranks[4] === 14);

  if (isStraight && isFlush) {
    return [8, ranks[4] === 14 ? 5 : ranks[4]];
  }
  if (groups[0][1] === 4) {
    return [7, groups[0][0], groups[1][0]];
  }
  if (groups[0][1] === 3 && groups[1][1] === 2) {
    return [6, groups[0][0], groups[1][0]];
  }
  if (isFlush) {
    return [5, ...ranks.slice().sort((a, b) => b - a)];
  }
  if (isStraight) {
    return [4, ranks[4] === 14 ? 5 : ranks[4]];
  }
  if (groups[0][1] === 3) {
    return [3, groups[0][0], ...groups.slice(1).map((g) => g[0]).sort((a, b) => b - a)];
  }
  if (groups[0][1] === 2 && groups[1][1] === 2) {
    return [2, groups[0][0], groups[1][0], groups[2][0]];
  }
  if (groups[0][1] === 2) {
    return [1, groups[0][0], ...groups.slice(1).map((g) => g[0]).sort((a, b) => b - a)];
  }
  return [0, ...ranks.slice().sort((a, b) => b - a)];
};

const compare = (a, b) => {
  for (let i = 0; i < Math.max(a.length, b.length); i++) {
    const av = a[i] || 0;
    const bv = b[i] || 0;
    if (av !== bv) return av - bv;
  }
  return 0;
};

export const bestHands = (hands) => {
  if (hands.length === 0) return [];
  const evaluated = hands.map((hand) => ({ hand, score: evaluate(hand) }));
  let best = evaluated[0].score;
  for (const item of evaluated) {
    if (compare(item.score, best) > 0) best = item.score;
  }
  return evaluated.filter((item) => compare(item.score, best) === 0).map((item) => item.hand);
};