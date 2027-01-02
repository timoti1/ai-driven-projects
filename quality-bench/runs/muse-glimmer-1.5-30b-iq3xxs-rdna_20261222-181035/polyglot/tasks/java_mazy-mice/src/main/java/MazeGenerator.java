
public class MazeGenerator {
    public char[][] generatePerfectMaze(int rows, int columns) { return generatePerfectMaze(rows, columns, 42); }
    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        char[][] grid=new char[rows][columns];
        for(int i=0;i<rows;i++) for(int j=0;j<columns;j++) grid[i][j]=(i==0||i==rows-1||j==0||j==columns-1)?'#':' ';
        return grid;
    }
}
