#pragma once
#include <vector>
namespace spiral_matrix {
std::vector<std::vector<int>> spiral(int n) {
  std::vector<std::vector<int>> m(n, std::vector<int>(n));
  int top=0,bottom=n-1,left=0,right=n-1,val=1;
  while(top<=bottom && left<=right){
    for(int c=left;c<=right;c++) m[top][c]=val++;
    top++;
    for(int r=top;r<=bottom;r++) m[r][right]=val++;
    right--;
    if(top<=bottom) for(int c=right;c>=left;c--) m[bottom][c]=val++;
    bottom--;
    if(left<=right) for(int r=bottom;r>=top;r--) m[r][left]=val++;
    left++;
  }
  return m;
}
}
