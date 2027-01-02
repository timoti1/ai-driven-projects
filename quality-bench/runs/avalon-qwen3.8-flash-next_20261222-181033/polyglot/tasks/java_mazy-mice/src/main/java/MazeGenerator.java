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
        if (rows < 5 || columns < 5 || rows > 100 || columns > 100) {
            throw new IllegalArgumentException(
                "Maze must be between 5 and 100 cells in size");
        }

        Random random = new Random(seed);

        boolean[][] horizontal = new boolean[rows + 1][columns];
        boolean[][] vertical = new boolean[rows][columns + 1];
        for (int row = 0; row <= rows; row += 1) {
            for (int column = 0; column < columns; column += 1) {
                horizontal[row][column] = true;
            }
        }
        for (int row = 0; row < rows; row += 1) {
            for (int column = 0; column <= columns; column += 1) {
                vertical[row][column] = true;
            }
        }

        boolean[][] visited = new boolean[rows][columns];
        Deque<int[]> stack = new ArrayDeque<>();
        stack.push(new int[] {0, 0});
        visited[0][0] = true;

        while (!stack.isEmpty()) {
            int[] cell = stack.peek();
            int row = cell[0];
            int column = cell[1];
            List<int[]> neighbours = unvisitedNeighbours(row, column, visited);
            if (neighbours.isEmpty()) {
                stack.pop();
                continue;
            }
            int[] chosen = neighbours.get(random.nextInt(neighbours.size()));
            visited[chosen[0]][chosen[1]] = true;
            carve(horizontal, vertical, row, column, chosen[0], chosen[1]);
            stack.push(chosen);
        }

        int entranceRow = random.nextInt(rows);
        int exitRow = random.nextInt(rows);
        vertical[entranceRow][0] = false;
        vertical[exitRow][columns] = false;

        return render(horizontal, vertical, rows, columns, entranceRow, exitRow);
    }

    private void carve(boolean[][] horizontal, boolean[][] vertical,
                       int row, int column, int nextRow, int nextColumn) {
        if (nextRow == row - 1) {
            horizontal[row][column] = false;
        } else if (nextRow == row + 1) {
            horizontal[row + 1][column] = false;
        } else if (nextColumn == column - 1) {
            vertical[row][column] = false;
        } else if (nextColumn == column + 1) {
            vertical[row][column + 1] = false;
        }
    }

    private List<int[]> unvisitedNeighbours(int row, int column, boolean[][] visited) {
        List<int[]> result = new ArrayList<>();
        if (row > 0 && !visited[row - 1][column]) {
            result.add(new int[] {row - 1, column});
        }
        if (row + 1 < visited.length && !visited[row + 1][column]) {
            result.add(new int[] {row + 1, column});
        }
        if (column > 0 && !visited[row][column - 1]) {
            result.add(new int[] {row, column - 1});
        }
        if (column + 1 < visited[row].length && !visited[row][column + 1]) {
            result.add(new int[] {row, column + 1});
        }
        return result;
    }

    private char[][] render(boolean[][] horizontal, boolean[][] vertical, int rows,
                            int columns, int entranceRow, int exitRow) {
        char[][] grid = new char[2 * rows + 1][2 * columns + 1];
        for (int row = 0; row < grid.length; row += 1) {
            for (int column = 0; column < grid[row].length; column += 1) {
                grid[row][column] = ' ';
            }
        }

        for (int row = 0; row <= rows; row += 1) {
            for (int column = 0; column < columns; column += 1) {
                if (horizontal[row][column]) {
                    grid[2 * row][2 * column + 1] = '\u2500';
                }
            }
        }
        for (int row = 0; row < rows; row += 1) {
            for (int column = 0; column <= columns; column += 1) {
                if (vertical[row][column]) {
                    grid[2 * row + 1][2 * column] = '\u2502';
                }
            }
        }

        for (int row = 0; row <= rows; row += 1) {
            for (int column = 0; column <= columns; column += 1) {
                boolean left = column > 0 && horizontal[row][column - 1];
                boolean right = column < columns && horizontal[row][column];
                boolean up = row > 0 && vertical[row - 1][column];
                boolean down = row < rows && vertical[row][column];
                grid[2 * row][2 * column] = pillar(left, right, up, down);
            }
        }

        grid[2 * entranceRow + 1][0] = '\u21E8';
        grid[2 * exitRow + 1][2 * columns] = '\u21E8';
        return grid;
    }

    private char pillar(boolean left, boolean right, boolean up, boolean down) {
        int code = (left ? 1 : 0) + (right ? 2 : 0) + (up ? 4 : 0) + (down ? 8 : 0);
        switch (code) {
            case 0: return ' ';
            case 1: return '\u2500';
            case 2: return '\u2500';
            case 3: return '\u2500';
            case 4: return '\u2502';
            case 5: return '\u2518';
            case 6: return '\u2514';
            case 7: return '\u2534';
            case 8: return '\u2502';
            case 9: return '\u2510';
            case 10: return '\u250C';
            case 11: return '\u252C';
            case 12: return '\u2502';
            case 13: return '\u2524';
            case 14: return '\u251C';
            default: return '\u253C';
        }
    }
}
