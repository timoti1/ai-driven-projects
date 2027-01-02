const LINES = [
  [0, 1, 2],
  [3, 4, 5],
  [6, 7, 8],
  [0, 3, 6],
  [1, 4, 7],
  [2, 5, 8],
  [0, 4, 8],
  [2, 4, 6],
];

export const gamestate = (board) => {
  const b = Array.isArray(board) ? [...board] : [...String(board)];
  if (b.length !== 9) throw new Error("invalid board");

  const xCount = b.filter((c) => c === "X").length;
  const oCount = b.filter((c) => c === "O").length;
  if (xCount !== oCount && xCount !== oCount + 1) {
    throw new Error("invalid board: wrong turn order");
  }

  let winner = null;
  for (const [a, c, d] of LINES) {
    if (b[a] !== " " && b[a] === b[c] && b[c] === b[d]) {
      winner = b[a];
      break;
    }
  }

  if (winner) {
    const total = xCount + oCount;
    if (winner === "X") {
      if (xCount !== oCount + 1) throw new Error("invalid board: wrong number of moves");
    } else {
      if (xCount !== oCount) throw new Error("invalid board: wrong number of moves");
    }
    return `win: ${winner}`;
  }

  if (xCount + oCount === 9) return "draw";
  return "ongoing";
};