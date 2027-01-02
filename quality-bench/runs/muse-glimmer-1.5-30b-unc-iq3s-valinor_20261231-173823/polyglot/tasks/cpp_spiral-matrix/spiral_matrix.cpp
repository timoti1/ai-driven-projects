#include "spiral_matrix.h"
namespace spiral_matrix {
std::vector<std::vector<int>> spiral(int n){ std::vector<std::vector<int>> out(n, std::vector<int>(n)); int val=1; int top=0,bottom=n-1,left=0,right=n-1; while(top<=bottom&&left<=right){ for(int c=left;c<=right;c++) out[top][c]=val++; top++; for(int r=top;r<=bottom;r++) out[r][right]=val++; right--; if(top<=bottom) for(int c=right;c>=left;c--) out[bottom][c]=val++; bottom--; if(left<=right) for(int r=bottom;r>=top;r--) out[r][left]=val++; left++; } return out; }
}