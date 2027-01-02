export const gamestate = (board) => {
  let cells;
  if (Array.isArray(board)) {
    cells = board.flatMap(row => Array.isArray(row) ? row : [row]);
    if (cells.length === 3 && board.every(row => typeof row === 'string')) {
      cells = board.flatMap(row => [...row]);
    }
  } else if (typeof board === 'string') {
    cells = [...board];
  } else {
    throw new Error('Invalid board');
  }
  if (cells.length !== 9 || cells.some(cell => !['X', 'O', ' ', '.'].includes(cell))) {
    throw new Error('Invalid board');
  }
  cells = cells.map(cell => cell === '.' ? ' ' : cell);
  const xCount = cells.filter(cell => cell === 'X').length;
  const oCount = cells.filter(cell => cell === 'O').length;
  if (oCount > xCount || xCount > oCount + 1) throw new Error('Invalid turn order');

  const lines = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6],
  ];
  const wins = mark => lines.some(line => line.every(index => cells[index] === mark));
  const xWins = wins('X');
  const oWins = wins('O');
  if (xWins && oWins) throw new Error('Game continued after a win');
  if (xWins && xCount !== oCount + 1) throw new Error('Game continued after a win');
  if (oWins && xCount !== oCount) throw new Error('Game continued after a win');
  if (xWins || oWins) return 'win';
  if (xCount + oCount === 9) return 'draw';
  return 'ongoing';
};
