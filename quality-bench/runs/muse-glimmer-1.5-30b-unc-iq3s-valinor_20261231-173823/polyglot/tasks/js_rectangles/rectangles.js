
export function count(grid){ let total=0; const rows=grid.length; for(let r1=0;r1<rows;r1++) for(let c1=0;c1<grid[r1].length;c1++){ if(grid[r1][c1]!=='\u250c') continue; for(let r2=r1+1;r2<rows;r2++) for(let c2=c1+1;c2<grid[r2].length;c2++){ if(grid[r2][c2]==='\u2510'&&grid[r1][c2]==='\u2510'&&grid[r2][c1]==='\u2510'&&grid[r1][c2]==='\u2510'){} if(grid[r2][c2]==='\u2510'&&grid[r1][c2]==='\u2510'&&grid[r2][c1]==='\u2510'){ // check corners: top-left ┌, top-right ┐, bottom-left └, bottom-right ┘
 if(grid[r1][c2]==='\u2510'&&grid[r2][c1]==='\u2510') total++; } } } return total; }
