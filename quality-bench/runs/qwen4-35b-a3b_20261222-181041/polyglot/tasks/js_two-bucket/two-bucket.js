export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, bucket) {
    this._one = bucketOne;
    this._two = bucketTwo;
    this._goal = goal;
    this._start = bucket;
  }

  solve() {
    const one = this._one;
    const two = this._two;
    const goal = this._goal;
    if (goal > Math.max(one, two)) {
      throw new Error("goal is higher than the biggest bucket");
    }

    const start = this._start === "one" ? [one, 0] : [0, two];
    const startEmptyFull = this._start === "one" ? [0, two] : [one, 0];

    const neighbors = ([a, b]) => [
      [one, b],
      [a, two],
      [0, b],
      [a, 0],
      (() => {
        const pour = a + b;
        const nb = Math.min(pour, two);
        return [pour - nb, nb];
      })(),
      (() => {
        const pour = a + b;
        const na = Math.min(pour, one);
        return [na, pour - na];
      })(),
    ];

    const key = (s) => `${s[0]},${s[1]}`;
    const seen = new Set([key(start)]);
    const queue = [[start, 1]];
    while (queue.length) {
      const [state, steps] = queue.shift();
      const [a, b] = state;
      if (a === goal) {
        return { moves: steps, goalBucket: "one", otherBucket: b };
      }
      if (b === goal) {
        return { moves: steps, goalBucket: "two", otherBucket: a };
      }
      for (const next of neighbors(state)) {
        const k = key(next);
        if (seen.has(k)) continue;
        if (next[0] === startEmptyFull[0] && next[1] === startEmptyFull[1]) continue;
        seen.add(k);
        queue.push([next, steps + 1]);
      }
    }
    throw new Error("goal is not measurable");
  }
}