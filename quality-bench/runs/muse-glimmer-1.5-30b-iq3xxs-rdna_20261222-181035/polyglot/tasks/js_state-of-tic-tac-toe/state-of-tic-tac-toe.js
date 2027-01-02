
export const gamestate = (board) => {
  const flat=board.join('');
  const countX=(flat.match(/X/g)||[]).length, countO=(flat.match(/O/g)||[]).length;
  if(countO>countX || countX-countO>1) throw new Error('Impossible board');
  const wins=(p)=>{
    for(let r=0;r<3;r++) if(board[r]===p+p+p) return true;
    for(let c=0;c<3;c++) if(board[0][c]===p && board[1][c]===p && board[2][c]===p) return true;
    if(board[0][0]===p && board[1][1]===p && board[2][2]===p) return true;
    if(board[0][2]===p && board[1][1]===p && board[2][0]===p) return true;
    return false;
  };
  const xw=wins('X'), ow=wins('O');
  if(xw && ow) throw new Error('Impossible board');
  if(xw && countX!==countO+1) throw new Error('Impossible board');
  if(ow && countX!==countO) throw new Error('Impossible board');
  if(xw) return 'X';
  if(ow) return 'O';
  if(countX+countO===9) return 'draw';
  return 'ongoing';
};
