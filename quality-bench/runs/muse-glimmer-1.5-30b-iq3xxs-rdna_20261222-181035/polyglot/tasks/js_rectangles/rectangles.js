
export function count(grid){
  const rows=grid.length; if(!rows) return 0; const cols=grid[0].length;
  let count=0;
  for(let r1=0;r1<rows;r1++) for(let c1=0;c1<cols;c1++) if(grid[r1][c1]==='*')
    for(let r2=r1;r2<rows;r2++) for(let c2=c1;c2<cols;c2++) if(grid[r2][c2]==='*'){
      if(r1===r2 && c1===c2) continue;
      // check all four corners are * and rectangle edges? For axis-aligned rectangles, corners must be * and interior? Count rectangles formed by * corners where edges are all *? In exercism, count rectangles whose corners are * and all points on perimeter? Actually definition: rectangle with corners at * and all boundary cells are *? Need check: typical solution counts pairs of * as opposite corners where all points on edges are *.
      let ok=true;
      for(let c=c1;c<=c2;c++) if(grid[r1][c]!=='*'||grid[r2][c]!=='*') ok=false;
      for(let r=r1;r<=r2;r++) if(grid[r][c1]!=='*'||grid[r][c2]!=='*') ok=false;
      if(ok) count++;
    }
  return count;
}
