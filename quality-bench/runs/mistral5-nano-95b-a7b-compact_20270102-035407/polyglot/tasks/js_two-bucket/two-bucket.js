export class TwoBucket {
  constructor(bucketOne, bucketTwo, goal, startBucket) {
    this.args = [bucketOne, bucketTwo, goal, startBucket];
  }
  solve(...args) {
    const [bucketOne, bucketTwo, goal, startBucket] = args.length ? args : this.args;
    if (bucketOne <= 0 || bucketTwo <= 0 || goal <= 0 || !['one','two'].includes(startBucket)) throw new Error('invalid input');
    const capacities = [bucketOne, bucketTwo];
    const start = startBucket === 'one' ? 0 : 1;
    const initial = [0, 0]; initial[start] = capacities[start];
    const queue = [[initial, 1]];
    const seen = new Set([initial.join(',')]);
    const forbidden = state => state[start] === 0 && state[1 - start] === capacities[1 - start];
    for (let head = 0; head < queue.length; head++) {
      const [state, moves] = queue[head];
      if (state.includes(goal)) {
        const bucket = state[0] === goal ? 0 : 1;
        return { moves, goalBucket: bucket === 0 ? 'one' : 'two', otherBucket: state[1 - bucket] };
      }
      const [a,b] = state;
      const candidates = [[capacities[0],b],[a,capacities[1]],[0,b],[a,0],
        [a-Math.min(a,capacities[1]-b),b+Math.min(a,capacities[1]-b)],
        [a+Math.min(b,capacities[0]-a),b-Math.min(b,capacities[0]-a)]];
      for (const next of candidates) {
        const key = next.join(',');
        if (next.join(',') === state.join(',') || seen.has(key) || forbidden(next)) continue;
        seen.add(key); queue.push([next, moves + 1]);
      }
    }
    throw new Error('no solution');
  }
}
