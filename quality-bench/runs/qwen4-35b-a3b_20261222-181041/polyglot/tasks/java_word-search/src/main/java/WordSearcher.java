import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

class WordSearcher {

    private static final int[][] DIRECTIONS = {
        {0, 1}, {0, -1}, {1, 0}, {-1, 0},
        {1, 1}, {1, -1}, {-1, 1}, {-1, -1}
    };

    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        Map<String, Optional<WordLocation>> result = new LinkedHashMap<>();
        int rows = grid.length;
        int cols = rows == 0 ? 0 : grid[0].length;
        for (String word : words) {
            Optional<WordLocation> location = Optional.empty();
            for (int r = 0; r < rows && location.isEmpty(); r++) {
                for (int c = 0; c < cols && location.isEmpty(); c++) {
                    for (int[] dir : DIRECTIONS) {
                        if (matches(grid, r, c, word, dir[0], dir[1], rows, cols)) {
                            location = Optional.of(new WordLocation(
                                new Pair(c, r),
                                new Pair(c + dir[1] * (word.length() - 1),
                                          r + dir[0] * (word.length() - 1))));
                        }
                    }
                }
            }
            result.put(word, location);
        }
        return result;
    }

    private boolean matches(char[][] grid, int r, int c, String word,
                            int dr, int dc, int rows, int cols) {
        for (int i = 0; i < word.length(); i++) {
            int nr = r + dr * i;
            int nc = c + dc * i;
            if (nr < 0 || nr >= rows || nc < 0 || nc >= cols) {
                return false;
            }
            if (grid[nr][nc] != word.charAt(i)) {
                return false;
            }
        }
        return true;
    }
}