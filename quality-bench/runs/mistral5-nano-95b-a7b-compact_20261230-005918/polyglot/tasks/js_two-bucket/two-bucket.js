export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, startBucket) {
    if (bucketOne && typeof bucketOne === 'object') {
      const options = bucketOne;
      bucketOne = options.bucketOne ?? options.bucket1 ?? options.one;
      bucketTwo = options.bucketTwo ?? options.bucket2 ?? options.two;
      goal = options.goal ?? options.desired;
      startBucket = options.startBucket ?? options.start ?? options.first;
    }
    if (!Number.isInteger(bucketOne) || !Number.isInteger(bucketTwo) || bucketOne <= 0 || bucketTwo <= 0 ||
        !Number.isInteger(goal) || goal <= 0 || !['one', 'two'].includes(startBucket)) {
      throw new Error('Invalid bucket arguments');
    }
    this.bucketOne = bucketOne;
    this.bucketTwo = bucketTwo;
    this.goal = goal;
    this.startBucket = startBucket;
  }

  solve() {
    const capacity1 = this.bucketOne;
    const capacity2 = this.bucketTwo;
    const goal = this.goal;
    const start = this.startBucket;
    if (goal > Math.max(capacity1, capacity2)) throw new Error('Goal cannot be reached');
    const key = (one, two) => `${one},${two}`;
    const forbidden = (one, two) => start === 'one'
      ? one === 0 && two === capacity2
      : two === 0 && one === capacity1;
    const initial = start === 'one' ? [capacity1, 0] : [0, capacity2];
    const queue = [{ one: initial[0], two: initial[1], moves: 1 }];
    const visited = new Set([key(initial[0], initial[1])]);
    let head = 0;
    const goalResult = (state) => {
      if (state.one === goal && state.two === goal) {
        return { moves: state.moves, goalBucket: start, otherBucket: start === 'one' ? state.two : state.one };
      }
      if (state.one === goal) return { moves: state.moves, goalBucket: 'one', otherBucket: state.two };
      if (state.two === goal) return { moves: state.moves, goalBucket: 'two', otherBucket: state.one };
      return null;
    };
    const initialResult = goalResult(queue[0]);
    if (initialResult) return initialResult;
    while (head < queue.length) {
      const state = queue[head++];
      const [one, two] = [state.one, state.two];
      const nextStates = [
        [capacity1, two],
        [one, capacity2],
        [0, two],
        [one, 0],
        [one - Math.min(one, capacity2 - two), two + Math.min(one, capacity2 - two)],
        [one + Math.min(two, capacity1 - one), two - Math.min(two, capacity1 - one)],
      ];
      for (const [nextOne, nextTwo] of nextStates) {
        if (forbidden(nextOne, nextTwo)) continue;
        const nextKey = key(nextOne, nextTwo);
        if (visited.has(nextKey)) continue;
        visited.add(nextKey);
        const next = { one: nextOne, two: nextTwo, moves: state.moves + 1 };
        const result = goalResult(next);
        if (result) return result;
        queue.push(next);
      }
    }
    throw new Error('Goal cannot be reached');
  }
}
