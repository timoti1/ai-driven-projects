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
  const cells = (Array.isArray(board) ? board : [board])
    .map((row) => String(row))
    .join('');

  if (cells.length !== 9) throw new Error('Invalid board');

  const countX = (cells.match(/X/g) || []).length;
  const countO = (cells.match(/O/g) || []).length;

  if (countX > countO + 1) {
    throw new Error('Wrong turn order: X went twice');
  }
  if (countO > countX) {
    throw new Error('Wrong turn order: O started');
  }

  const winsFor = (mark) => {
    let count = 0;
    for (const line of LINES) {
      if (line.every((index) => cells[index] === mark)) count += 1;
    }
    return count;
  };

  const xWins = winsFor('X') > 0;
  const oWins = winsFor('O') > 0;

  if (xWins && oWins) throw new Error('Impossible state: both players cannot win');
  if (xWins && countX !== countO + 1) {
    throw new Error('Impossible state: X wins but it is O\'s turn');
  }
  if (oWins && countX !== countO) {
    throw new Error('Impossible state: O wins but it is X\'s turn');
  }

  if (xWins) return 'WINNER_X';
  if (oWins) return 'WINNER_O';
  if (countX + countO === 9) return 'DRAW';
  return 'INCOMPLETE';
};
