import java.util.*;
public class MazeGenerator {
    public char[][] generatePerfectMaze(int rows, int columns) { return generatePerfectMaze(rows, columns, 0); }
    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        // Grid of cells (rows x columns), each cell 3x3? Exercism expects char grid 2*rows+1 x 2*cols+1 with walls '#', paths ' ', entrance/exit.
        int h=2*rows+1, w=2*columns+1; char[][] g=new char[h][w]; for(char[] row:g) Arrays.fill(row,'#');
        Random rand=new Random(seed);
        boolean[][] visited=new boolean[rows][columns];
        Deque<int[]> stack=new ArrayDeque<>(); stack.push(new int[]{0,0}); visited[0][0]=true; g[1][1]=' ';
        while(!stack.isEmpty()){ int[] cur=stack.peek(); List<int[]> neigh=new ArrayList<>(); int[][] dirs={{1,0},{-1,0},{0,1},{0,-1}}; for(int[] d:dirs){ int nx=cur[0]+d[0], ny=cur[1]+d[1]; if(nx>=0&&nx<rows&&ny>=0&&ny<columns&&!visited[nx][ny]) neigh.add(new int[]{nx,ny}); } if(neigh.isEmpty()) stack.pop(); else { int[] n=neigh.get(rand.nextInt(neigh.size())); g[2*cur[0]+1+ (n[0]-cur[0]) ][2*cur[1]+1+(n[1]-cur[1])]=' '; g[2*n[0]+1][2*n[1]+1]=' '; visited[n[0]][n[1]]=true; stack.push(n); } }
        g[1][0]=' '; g[h-2][w-1]=' ';
        return g;
    }
}