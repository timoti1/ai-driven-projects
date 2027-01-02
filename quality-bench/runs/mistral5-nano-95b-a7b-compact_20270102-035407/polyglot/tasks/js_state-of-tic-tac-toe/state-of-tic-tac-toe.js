export const gamestate = (board) => {
  let cells;
  if (typeof board === 'string') cells = [...board].filter(char => char === 'X' || char === 'O');
  else if (Array.isArray(board) && board.length === 9 && board.every(cell => typeof cell === 'string' && cell.length === 1)) cells = [...board];
  else if (Array.isArray(board) && board.length === 3 && board.every(row => typeof row === 'string')) {
    cells = [...board.join('')].map(cell => cell === 'X' || cell === 'O' ? cell : ' ');
  } else if (Array.isArray(board)) {
    cells = board.flat().map(cell => cell === 'X' || cell === 'O' ? cell : ' ');
  } else throw new Error('invalid board');
  if (cells.length > 9 || cells.some(cell => cell !== 'X' && cell !== 'O' && cell !== ' ')) throw new Error('invalid board');
  const xCount = cells.filter(cell => cell === 'X').length;
  const oCount = cells.filter(cell => cell === 'O').length;
  if (xCount !== oCount && xCount !== oCount + 1) throw new Error('invalid turn order');
  const lines = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];
  const winners = state => lines.filter(line => state[line[0]] !== ' ' && line.every(index => state[index] === state[line[0]])).map(line => state[line[0]]);
  const initial = Array(9).fill(' ');
  for (let i = 0; i < 9; i++) initial[i] = cells[i] || ' ';
  const winningPlayers = winners(initial);
  if (winningPlayers.includes('X') && winningPlayers.includes('O')) throw new Error('invalid board');
  if (winningPlayers.length) {
    const player = winningPlayers[0];
    if ((player === 'X' && xCount !== oCount + 1) || (player === 'O' && xCount !== oCount)) throw new Error('invalid turn order');
    let reachable = false;
    for (let i = 0; i < 9; i++) {
      if (initial[i] !== player) continue;
      const previous = initial.slice(); previous[i] = ' ';
      if (!winners(previous).length) { reachable = true; break; }
    }
    if (!reachable) throw new Error('game continued after win');
    return 'win';
  }
  return cells.length === 9 ? 'draw' : 'ongoing';
};
