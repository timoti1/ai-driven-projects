import java.util.ArrayDeque;
import java.util.Random;

public class MazeGenerator {
    private static final int NORTH = 1;
    private static final int EAST = 2;
    private static final int SOUTH = 4;
    private static final int WEST = 8;

    public char[][] generatePerfectMaze(int rows, int columns) {
        return generate(rows, columns, new Random());
    }

    public char[][] generatePerfectMaze(int rows, int columns, int seed) {
        return generate(rows, columns, new Random(seed));
    }

    private char[][] generate(int rows, int columns, Random random) {
        if (rows < 5 || columns < 5 || rows > 100 || columns > 100) {
            throw new IllegalArgumentException("Maze dimensions must be between 5 and 100 cells");
        }
        final int height = 2 * rows + 1;
        final int width = 2 * columns + 1;
        final boolean[][] segments = new boolean[height][width];
        for (int row = 0; row < height; row++) {
            for (int column = 0; column < width; column++) {
                if ((row % 2 == 1 && column % 2 == 0) || (row % 2 == 0 && column % 2 == 1)) {
                    segments[row][column] = true;
                }
            }
        }
        final boolean[][] visited = new boolean[rows][columns];
        final ArrayDeque<int[]> stack = new ArrayDeque<>();
        final int startRow = random.nextInt(rows);
        final int startColumn = random.nextInt(columns);
        visited[startRow][startColumn] = true;
        stack.push(new int[] {startRow, startColumn});
        final int[] rowDelta = {-1, 1, 0, 0};
        final int[] columnDelta = {0, 0, -1, 1};
        while (!stack.isEmpty()) {
            final int[] current = stack.peek();
            final int row = current[0];
            final int column = current[1];
            final ArrayDeque<int[]> choices = new ArrayDeque<>();
            for (int direction = 0; direction < 4; direction++) {
                final int nextRow = row + rowDelta[direction];
                final int nextColumn = column + columnDelta[direction];
                if (nextRow >= 0 && nextRow < rows && nextColumn >= 0 && nextColumn < columns
                        && !visited[nextRow][nextColumn]) {
                    choices.addLast(new int[] {nextRow, nextColumn});
                }
            }
            if (choices.isEmpty()) {
                stack.pop();
                continue;
            }
            int choice = random.nextInt(choices.size());
            int index = 0;
            for (final int[] candidate : choices) {
                if (index++ == choice) {
                    final int nextRow = candidate[0];
                    final int nextColumn = candidate[1];
                    if (nextRow == row) {
                        segments[2 * row + 1][2 * Math.min(column, nextColumn) + 2] = false;
                    } else {
                        segments[2 * Math.max(row, nextRow)][2 * column + 1] = false;
                    }
                    visited[nextRow][nextColumn] = true;
                    stack.push(candidate);
                    break;
                }
            }
        }
        final int entranceRow = random.nextInt(rows);
        final int exitRow = random.nextInt(rows);
        segments[2 * entranceRow + 1][0] = false;
        segments[2 * exitRow + 1][width - 1] = false;

        final char[][] maze = new char[height][width];
        for (int row = 0; row < height; row++) {
            for (int column = 0; column < width; column++) maze[row][column] = ' ';
        }
        for (int row = 0; row < height; row++) {
            for (int column = 0; column < width; column++) {
                if (segments[row][column]) maze[row][column] = row % 2 == 1 ? '│' : '─';
            }
        }
        for (int row = 0; row < height; row += 2) {
            for (int column = 0; column < width; column += 2) {
                int connections = 0;
                if (row > 0 && segments[row - 1][column]) connections |= NORTH;
                if (column + 1 < width && segments[row][column + 1]) connections |= EAST;
                if (row + 1 < height && segments[row + 1][column]) connections |= SOUTH;
                if (column > 0 && segments[row][column - 1]) connections |= WEST;
                maze[row][column] = connectionCharacter(connections);
            }
        }
        maze[2 * entranceRow + 1][0] = '⇨';
        maze[2 * exitRow + 1][width - 1] = '⇨';
        return maze;
    }

    private char connectionCharacter(int connections) {
        if (connections == 0) return ' ';
        if (connections == (NORTH | SOUTH)) return '│';
        if (connections == (EAST | WEST)) return '─';
        if (connections == (NORTH | EAST)) return '└';
        if (connections == (NORTH | WEST)) return '┘';
        if (connections == (SOUTH | EAST)) return '┌';
        if (connections == (SOUTH | WEST)) return '┐';
        if (connections == (NORTH | SOUTH | EAST)) return '├';
        if (connections == (NORTH | SOUTH | WEST)) return '┤';
        if (connections == (NORTH | EAST | WEST)) return '┴';
        if (connections == (SOUTH | EAST | WEST)) return '┬';
        if (connections == (NORTH | EAST | SOUTH | WEST)) return '┼';
        if ((connections & (NORTH | SOUTH)) != 0) return '│';
        return '─';
    }
}
