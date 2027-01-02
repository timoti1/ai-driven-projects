import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

class Point {
    public final int row;
    public final int column;
    public Point(int row, int column) { this.row = row; this.column = column; }
    public int getRow() { return row; }
    public int getColumn() { return column; }
    @Override public boolean equals(Object obj) {
        return obj instanceof Point other && row == other.row && column == other.column;
    }
    @Override public int hashCode() { return 31 * row + column; }
}

class WordLocation {
    public final Point start;
    public final Point end;
    public WordLocation(Point start, Point end) { this.start = start; this.end = end; }
    public WordLocation(int startRow, int startColumn, int endRow, int endColumn) {
        this(new Point(startRow, startColumn), new Point(endRow, endColumn));
    }
    public Point getStart() { return start; }
    public Point getEnd() { return end; }
    @Override public boolean equals(Object obj) {
        return obj instanceof WordLocation other && start.equals(other.start) && end.equals(other.end);
    }
    @Override public int hashCode() { return 31 * start.hashCode() + end.hashCode(); }
}

class WordSearcher {
    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        Map<String, Optional<WordLocation>> result = new HashMap<>();
        int[][] directions = {{0,1},{0,-1},{1,0},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1}};
        for (String word : words) {
            Optional<WordLocation> found = Optional.empty();
            if (!word.isEmpty() && grid.length > 0) {
                outer: for (int row = 0; row < grid.length; row++) {
                    for (int column = 0; column < grid[row].length; column++) {
                        if (grid[row][column] != word.charAt(0)) continue;
                        for (int[] direction : directions) {
                            int dr = direction[0], dc = direction[1];
                            int endRow = row + dr * (word.length() - 1), endColumn = column + dc * (word.length() - 1);
                            if (endRow < 0 || endRow >= grid.length || endColumn < 0 || endColumn >= grid[endRow].length) continue;
                            boolean matches = true;
                            for (int i = 0; i < word.length(); i++) {
                                int r = row + dr * i, c = column + dc * i;
                                if (r >= grid.length || c >= grid[r].length || grid[r][c] != word.charAt(i)) { matches = false; break; }
                            }
                            if (matches) {
                                found = Optional.of(new WordLocation(new Point(row, column), new Point(endRow, endColumn)));
                                break outer;
                            }
                        }
                    }
                }
            }
            result.put(word, found);
        }
        return result;
    }
}
