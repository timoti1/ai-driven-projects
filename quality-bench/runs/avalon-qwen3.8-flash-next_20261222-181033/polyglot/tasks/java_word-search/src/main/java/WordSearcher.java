import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

class WordSearcher {

    private static final int[] DELTAS_X = {1, -1, 0, 0, 1, 1, -1, -1};
    private static final int[] DELTAS_Y = {0, 0, 1, -1, 1, -1, 1, -1};

    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        Map<String, Optional<WordLocation>> results = new HashMap<>();
        for (String word : words) {
            results.put(word, find(word, grid));
        }
        return results;
    }

    private Optional<WordLocation> find(final String word, final char[][] grid) {
        if (word.isEmpty() || grid.length == 0) {
            return Optional.empty();
        }
        final int rows = grid.length;
        final int columns = grid[0].length;

        for (int row = 0; row < rows; row += 1) {
            for (int column = 0; column < columns; column += 1) {
                for (int direction = 0; direction < DELTAS_X.length; direction += 1) {
                    final int deltaX = DELTAS_X[direction];
                    final int deltaY = DELTAS_Y[direction];
                    final int length = word.length();
                    final int endRow = row + deltaY * (length - 1);
                    final int endColumn = column + deltaX * (length - 1);
                    if (endRow < 0 || endRow >= rows || endColumn < 0 || endColumn >= columns) {
                        continue;
                    }
                    boolean matches = true;
                    for (int index = 0; index < length; index += 1) {
                        if (grid[row + deltaY * index][column + deltaX * index]
                                != word.charAt(index)) {
                            matches = false;
                            break;
                        }
                    }
                    if (matches) {
                        return Optional.of(new WordLocation(
                            new Pair(column + 1, row + 1),
                            new Pair(endColumn + 1, endRow + 1)));
                    }
                }
            }
        }
        return Optional.empty();
    }
}
