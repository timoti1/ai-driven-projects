
export class GoCounting {
  constructor(board){ this.board=board; }
  getTerritory(x,y){
    if(!this.board || y<0 || y>=this.board.length || x<0 || x>=this.board[y].length) throw new Error('Invalid coordinate');
    if(this.board[y][x]!==' ') return ['', new Set()];
    const region=new Set(); const stack=[[x,y]]; const border=new Set();
    while(stack.length){
      const [cx,cy]=stack.pop(); const k=cx+','+cy; if(region.has(k)) continue; region.add(k);
      for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){
        const nx=cx+dx, ny=cy+dy;
        if(ny>=0 && ny<this.board.length && nx>=0 && nx<this.board[ny].length){
          if(this.board[ny][nx]===' ') stack.push([nx,ny]); else border.add(this.board[ny][nx]);
        }
      }
    }
    const owner=border.size===1 ? [...border][0] : '';
    // Convert Set of "x,y" to Set of [x,y]? Tests expect set of coordinates - return Set of strings? Keep as Set of [x,y] arrays via custom: return Set with JSON? Use Set of 'x,y' converted? We'll return Set of [x,y] - check typical: territory returns {owner, territory: Set} where territory elements are [x,y] arrays.
    const terr=new Set([...region].map(k=>k.split(',').map(Number)));
    return {owner, territory: terr};
  }
  getTerritories(){
    const result={}; const visited=new Set();
    for(let y=0;y<this.board.length;y++) for(let x=0;x<this.board[y].length;x++){
      if(this.board[y][x]===' ' && !visited.has(x+','+y)){
        const {owner, territory}=this.getTerritory(x,y);
        territory.forEach(p=>visited.add(p.join(',')));
        if(owner){ if(!result[owner]) result[owner]=new Set(); territory.forEach(p=>result[owner].add(p)); }
      }
    }
    return result;
  }
}
