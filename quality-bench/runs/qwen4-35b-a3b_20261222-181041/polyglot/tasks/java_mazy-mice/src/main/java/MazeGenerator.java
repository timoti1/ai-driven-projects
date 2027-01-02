import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Random;

public class MazeGenerator {

    public char[][] generatePerfectMaze(int rows, int columns) {
        return generatePerfectMaze(rows, columns, new Random().nextInt());
    }

    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        if (rows < 1 || rows > 100 || columns < 1 || columns > 100) {
            throw new IllegalArgumentException("Maze must be between 1 and 100 cells.");
        }
        int height = 2 * rows + 1;
        int width = 2 * columns + 1;
        char[][] maze = new char[height][width];
        for (char[] row : maze) {
            java.util.Arrays.fill(row, ' ');
        }

        // Carve a perfect maze with recursive backtracker on the cell grid.
        boolean[][] visited = new boolean[rows][columns];
        // cellConnected[r][c] = {N,S,E,W} carved
        boolean[][][] carved = new boolean[rows][columns][4];
        Random rng = new Random(seed);
        Deque<int[]> stack = new ArrayDeque<>();
        int startR = rng.nextInt(rows);
        int startC = rng.nextInt(columns);
        stack.push(new int[]{startR, startC});
        visited[startR][startC] = true;
        int[][] dirs = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};
        while (!stack.isEmpty()) {
            int[] cur = stack.peek();
            List<int[]> neighbors = new ArrayList<>();
            for (int[] d : dirs) {
                int nr = cur[0] + d[0];
                int nc = cur[1] + d[1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < columns && !visited[nr][nc]) {
                    neighbors.add(new int[]{nr, nc, d[0], d[1]});
                }
            }
            if (neighbors.isEmpty()) {
                stack.pop();
                continue;
            }
            int[] next = neighbors.get(rng.nextInt(neighbors.size()));
            int nr = next[0], nc = next[1];
            markConnection(carved, cur[0], cur[1], nr, nc);
            visited[nr][nc] = true;
            stack.push(new int[]{nr, nc});
        }

        render(maze, carved, rows, columns);

        // Entrance and exit on the middle row.
        int midY = height / 2;
        maze[midY][0] = '\u21e8';
        maze[midY][width - 1] = '\u21e8';
        return maze;
    }

    private void markConnection(boolean[][][] carved, int r1, int c1, int r2, int c2) {
        if (r2 == r1 - 1) {
            carved[r1][c1][0] = true;
            carved[r2][c2][1] = true;
        } else if (r2 == r1 + 1) {
            carved[r1][c1][1] = true;
            carved[r2][c2][0] = true;
        } else if (c2 == c1 - 1) {
            carved[r1][c1][2] = true;
            carved[r2][c2][3] = true;
        } else {
            carved[r1][c1][3] = true;
            carved[r2][c2][2] = true;
        }
    }

    private void render(char[][] maze, boolean[][][] carved, int rows, int cols) {
        int height = 2 * rows + 1;
        int width = 2 * cols + 1;
        // Fill with wall characters, then carve passages.
        for (char[] row : maze) {
            java.util.Arrays.fill(row, ' ');
        }
        // Mark every wall point.
        for (int r = 0; r < height; r++) {
            for (int c = 0; c < width; c++) {
                if (r % 2 == 0 || c % 2 == 0) {
                    maze[r][c] = 'W'; // wall placeholder
                }
            }
        }
        // Cells are open spaces by default.
        for (int r = 1; r < height; r += 2) {
            for (int c = 1; c < width; c += 2) {
                maze[r][c] = ' ';
            }
        }
        // Carve connector points that are open.
        for (int r = 0; r < rows; r++) {
            for (int c = 0; c < cols; c++) {
                int pr = 2 * r + 1, pc = 2 * c + 1;
                if (carved[r][c][0]) maze[pr - 1][pc] = ' '; // north
                if (carved[r][c][1]) maze[pr + 1][pc] = ' '; // south
                if (carved[r][c][2]) maze[pr][pc - 1] = ' '; // west
                if (carved[r][c][3]) maze[pr][pc + 1] = ' '; // east
            }
        }
        // Border.
        for (int c = 1; c < width - 1; c++) {
            maze[0][c] = '\u2500';
            maze[height - 1][c] = '\u2500';
        }
        for (int r = 1; r < height - 1; r++) {
            maze[r][0] = '\u2502';
            maze[r][width - 1] = '\u2502';
        }
        maze[0][0] = '\u250c';
        maze[0][width - 1] = '\u2510';
        maze[height - 1][0] = '\u2514';
        maze[height - 1][width - 1] = '\u2518';

        // Interior wall junctions and segments.
        for (int r = 1; r < height - 1; r++) {
            for (int c = 1; c < width - 1; c++) {
                if (maze[r][c] != 'W') continue;
                boolean upWall = maze[r - 1][c] == 'W' || maze[r - 1][c] == '\u2502';
                boolean downWall = maze[r + 1][c] == 'W' || maze[r + 1][c] == '\u2502';
                boolean leftWall = maze[r][c - 1] == 'W' || maze[r][c - 1] == '\u2500';
                boolean rightWall = maze[r][c + 1] == 'W' || maze[r][c + 1] == '\u2500';
                // A neighbour counts as wall if it is still placeholder or already drawn.
                boolean nOpen = maze[r - 1][c] == ' ';
                boolean sOpen = maze[r + 1][c] == ' ';
                boolean wOpen = maze[r][c - 1] == ' ';
                boolean eOpen = maze[r][c + 1] == ' ';
                int arms = (nOpen ? 0 : 1) + (sOpen ? 0 : 1) + (wOpen ? 0 : 1) + (eOpen ? 0 : 1);
                if (arms >= 3) {
                    char ch;
                    if (!nOpen && !sOpen && !eOpen) ch = '\u2524';       // up, down, left
                    else if (!nOpen && !sOpen && !wOpen) ch = '\u251c';  // up, down, right
                    else if (!wOpen && !eOpen && !nOpen) ch = '\u2534';  // left, right, up
                    else ch = '\u252c';                                  // left, right, down
                    maze[r][c] = ch;
                } else if (arms == 2) {
                    if (!nOpen && !sOpen) maze[r][c] = '\u2502';
                    else if (!wOpen && !eOpen) maze[r][c] = '\u2500';
                    else if (!nOpen && !wOpen) maze[r][c] = '\u2518';
                    else if (!nOpen && !eOpen) maze[r][c] = '\u2514';
                    else if (!sOpen && !wOpen) maze[r][c] = '\u2510';
                    else maze[r][c] = '\u250c';
                } else if (arms == 1) {
                    if (!nOpen) maze[r][c] = '\u2502';
                    else if (!sOpen) maze[r][c] = '\u2502';
                    else if (!wOpen) maze[r][c] = '\u2500';
                    else maze[r][c] = '\u2500';
                } else {
                    maze[r][c] = ' ';
                }
            }
        }
    }
}