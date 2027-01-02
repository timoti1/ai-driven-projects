import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

class WordSearcher {
    private static final int[][] DIRECTIONS = {
        {1, 0}, {1, 1}, {0, 1}, {-1, 1},
        {-1, 0}, {-1, -1}, {0, -1}, {1, -1}
    };

    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        if (grid == null || grid.length == 0) {
            throw new IllegalArgumentException("Grid must not be empty");
        }
        final int size = grid.length;
        for (final char[] row : grid) {
            if (row == null || row.length != size) {
                throw new IllegalArgumentException("Grid must be square");
            }
        }
        final Map<String, Optional<WordLocation>> result = new HashMap<>();
        for (final String word : words) {
            result.put(word, find(word, grid));
        }
        return result;
    }

    private Optional<WordLocation> find(final String word, final char[][] grid) {
        if (word == null || word.isEmpty()) return Optional.empty();
        final int size = grid.length;
        for (int y = 0; y < size; y++) {
            for (int x = 0; x < size; x++) {
                for (final int[] direction : DIRECTIONS) {
                    final int dx = direction[0];
                    final int dy = direction[1];
                    int endX = x + dx * (word.length() - 1);
                    int endY = y + dy * (word.length() - 1);
                    if (endX < 0 || endX >= size || endY < 0 || endY >= size) continue;
                    boolean matches = true;
                    for (int index = 0; index < word.length(); index++) {
                        final int currentX = x + dx * index;
                        final int currentY = y + dy * index;
                        if (grid[currentY][currentX] != word.charAt(index)) {
                            matches = false;
                            break;
                        }
                    }
                    if (matches) {
                        return Optional.of(new WordLocation(new Pair(x, y), new Pair(endX, endY)));
                    }
                }
            }
        }
        return Optional.empty();
    }
}
