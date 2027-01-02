export const combinations = (...args) => {
  let sum, size, exclude = [];
  if (args.length === 1 && typeof args[0] === "object" && !Array.isArray(args[0])) {
    sum = args[0].sum;
    size = args[0].size;
    exclude = args[0].exclude || [];
  } else if (args.length === 1 && Array.isArray(args[0])) {
    // cage given as [sum, size, ...excluded]? fall through
    sum = args[0][0];
    size = args[0][1];
    exclude = args[0].slice(2);
  } else {
    sum = args[0];
    size = args[1];
    exclude = args[2] || [];
  }

  const banned = new Set(exclude);
  const results = [];

  const rec = (start, remaining, need, acc) => {
    if (acc.length === size) {
      if (need === 0) results.push([...acc]);
      return;
    }
    for (let d = start; d <= 9; d++) {
      if (banned.has(d)) continue;
      if (d > need) break;
      acc.push(d);
      rec(d + 1, remaining - 1, need - d, acc);
      acc.pop();
    }
  };

  rec(1, size, sum, []);
  results.sort((a, b) => {
    for (let i = 0; i < a.length; i++) {
      if (a[i] !== b[i]) return a[i] - b[i];
    }
    return 0;
  });
  return results;
};