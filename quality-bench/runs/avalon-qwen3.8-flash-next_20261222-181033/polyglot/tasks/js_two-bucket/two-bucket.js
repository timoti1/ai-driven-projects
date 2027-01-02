export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, startBucket) {
    this.capOne = bucketOne;
    this.capTwo = bucketTwo;
    this.goal = goal;
    this.startBucket = startBucket;
  }

  solve() {
    const capOne = this.capOne;
    const capTwo = this.capTwo;
    const goal = this.goal;
    const start = this.startBucket;
    const startOne = start === 'one';
    const startCap = startOne ? capOne : capTwo;
    const otherCap = startOne ? capTwo : capOne;

    const key = (a, b) => `${a},${b}`;
    const initial = startOne ? [startCap, 0] : [0, startCap];
    const seen = new Set([key(initial[0], initial[1])]);
    let frontier = [{ one: initial[0], two: initial[1], moves: 1 }];

    const check = (one, two, moves) => {
      if (one === goal) return { moves, goalBucket: 'one', otherBucket: two };
      if (two === goal) return { moves, goalBucket: 'two', otherBucket: one };
      return null;
    };

    const direct = check(initial[0], initial[1], 1);
    if (direct) return direct;

    while (frontier.length > 0) {
      const next = [];
      for (const state of frontier) {
        const { one, two } = state;
        const moves = state.moves;
        const candidates = [
          [capOne, two],
          [one, capTwo],
          [0, two],
          [one, 0],
        ];
        const pourOneToTwo = one + two > capTwo ? [one + two - capTwo, capTwo] : [0, one + two];
        const pourTwoToOne = one + two > capOne ? [capOne, one + two - capOne] : [one + two, 0];
        candidates.push(pourOneToTwo, pourTwoToOne);

        for (const [a, b] of candidates) {
          if (startOne && a === 0 && b === capTwo) continue;
          if (!startOne && b === 0 && a === capOne) continue;
          const id = key(a, b);
          if (seen.has(id)) continue;
          seen.add(id);
          const found = check(a, b, moves + 1);
          if (found) return found;
          next.push({ one: a, two: b, moves: moves + 1 });
        }
      }
      frontier = next;
    }

    throw new Error('Reached goal without a solution');
  }
}
