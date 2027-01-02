
export class Board {
  constructor(board){ this.board=board; }
  winner(){
    const rows=this.board.length; if(!rows) return '';
    const has=(ch, start, end)=>{
      const seen=new Set(); const stack=[];
      for(let r=0;r<rows;r++) for(let c=0;c<this.board[r].length;c++) if(this.board[r][c]===ch && start(r,c)) stack.push([r,c]);
      while(stack.length){
        const [r,c]=stack.pop(); const k=r+','+c; if(seen.has(k)) continue; seen.add(k);
        if(end(r,c)) return true;
        for(const [dr,dc] of [[0,1],[0,-1],[1,0],[-1,0],[1,1],[-1,-1]]){
          const nr=r+dr, nc=c+dc;
          if(nr>=0 && nr<rows && nc>=0 && nc<this.board[nr].length && this.board[nr][nc]===ch) stack.push([nr,nc]);
        }
      }
      return false;
    };
    if(has('O',(r)=>r===0,(r)=>r===rows-1)) return 'O';
    if(has('X',(_,c)=>c===0,(r,c)=>c===this.board[r].length-1)) return 'X';
    return '';
  }
}
