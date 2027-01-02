import java.util.*;

public class MazeGenerator {
    public char[][] generatePerfectMaze(int rows, int columns) {
        return generate(rows, columns, new Random());
    }

    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        return generate(rows, columns, new Random(seed));
    }

    private char[][] generate(int rows, int columns, Random random) {
        if (rows < 5 || rows > 100 || columns < 5 || columns > 100) throw new IllegalArgumentException("maze dimensions must be between 5 and 100");
        int height = 2 * rows + 1, width = 2 * columns + 1;
        char[][] maze = new char[height][width];
        for (int r = 0; r < height; r++) for (int c = 0; c < width; c++) {
            if (r % 2 == 1 && c % 2 == 1) maze[r][c] = ' ';
            else if (r % 2 == 1) maze[r][c] = '│';
            else if (c % 2 == 1) maze[r][c] = '─';
            else maze[r][c] = '┼';
        }
        boolean[][] visited = new boolean[rows][columns];
        Deque<int[]> stack = new ArrayDeque<>();
        visited[0][0] = true; stack.push(new int[]{0, 0});
        int[][] deltas = {{1,0},{-1,0},{0,1},{0,-1}};
        while (!stack.isEmpty()) {
            int[] current = stack.peek();
            List<int[]> options = new ArrayList<>();
            for (int[] d : deltas) {
                int nr = current[0] + d[0], nc = current[1] + d[1];
                if (nr >= 0 && nr < rows && nc >= 0 && nc < columns && !visited[nr][nc]) options.add(new int[]{nr, nc, d[0], d[1]});
            }
            if (options.isEmpty()) { stack.pop(); continue; }
            int[] next = options.get(random.nextInt(options.size()));
            int r = current[0], c = current[1], nr = next[0], nc = next[1];
            maze[2 * r + 1 + next[2]][2 * c + 1 + next[3]] = ' ';
            visited[nr][nc] = true; stack.push(new int[]{nr, nc});
        }
        for (int r = 0; r < height; r += 2) for (int c = 0; c < width; c += 2) maze[r][c] = intersection(maze, r, c);
        int entranceRow = 2 * (rows / 2) + 1;
        int exitRow = 2 * (rows / 2) + 1;
        maze[entranceRow][0] = '⇨'; maze[exitRow][width - 1] = '⇨';
        return maze;
    }

    private char intersection(char[][] maze, int r, int c) {
        boolean up = r > 0 && maze[r - 1][c] != ' ', down = r + 1 < maze.length && maze[r + 1][c] != ' ';
        boolean left = c > 0 && maze[r][c - 1] != ' ', right = c + 1 < maze[0].length && maze[r][c + 1] != ' ';
        if (up && right && !down && !left) return '└';
        if (down && right && !up && !left) return '┌';
        if (up && left && !down && !right) return '┘';
        if (down && left && !up && !right) return '┐';
        if (up && down && !left && !right) return '│';
        if (left && right && !up && !down) return '─';
        if (up && down && left && !right) return '├';
        if (up && down && right && !left) return '┤';
        if (up && left && right && !down) return '┴';
        if (down && left && right && !up) return '┬';
        if (up && down && left && right) return '┼';
        if (up && right) return '└';
        if (down && right) return '┌';
        if (up && left) return '┘';
        if (down && left) return '┐';
        if (left && right) return '─';
        if (up && down) return '│';
        return ' ';
    }
}
