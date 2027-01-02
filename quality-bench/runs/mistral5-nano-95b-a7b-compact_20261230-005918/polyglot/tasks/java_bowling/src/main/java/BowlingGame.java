import java.util.ArrayList;
import java.util.List;

class BowlingGame {
    private final List<Integer> rolls = new ArrayList<>();
    private boolean complete;

    void roll(int pins) {
        if (pins < 0 || pins > 10) throw new IllegalArgumentException("Pins must be between 0 and 10");
        if (complete) throw new IllegalStateException("Game is already complete");
        rolls.add(pins);
        try {
            complete = isStructurallyComplete();
        } catch (RuntimeException exception) {
            rolls.remove(rolls.size() - 1);
            throw exception;
        }
    }

    int score() {
        if (!complete) throw new IllegalStateException("Game is not complete");
        int rollIndex = 0;
        int total = 0;
        for (int frame = 0; frame < 9; frame++) {
            final int first = rolls.get(rollIndex);
            if (first == 10) {
                total += 10 + rolls.get(rollIndex + 1) + rolls.get(rollIndex + 2);
                rollIndex++;
            } else {
                final int second = rolls.get(rollIndex + 1);
                final int frameScore = first + second;
                rollIndex += 2;
                if (frameScore == 10) total += 10 + rolls.get(rollIndex);
                else total += frameScore;
            }
        }
        final int first = rolls.get(rollIndex);
        if (first == 10) {
            total += first + rolls.get(rollIndex + 1) + rolls.get(rollIndex + 2);
        } else {
            final int second = rolls.get(rollIndex + 1);
            total += first + second;
            if (first + second == 10) total += rolls.get(rollIndex + 2);
        }
        return total;
    }

    private boolean isStructurallyComplete() {
        int index = 0;
        for (int frame = 0; frame < 9; frame++) {
            if (index >= rolls.size()) return false;
            if (rolls.get(index) == 10) {
                index++;
            } else {
                if (index + 1 >= rolls.size()) return false;
                if (rolls.get(index) + rolls.get(index + 1) > 10) {
                    throw new IllegalArgumentException("A frame cannot knock down more than ten pins");
                }
                index += 2;
            }
        }
        if (index >= rolls.size()) return false;
        if (rolls.get(index) == 10) {
            if (index + 2 >= rolls.size()) return false;
            index += 3;
        } else {
            if (index + 1 >= rolls.size()) return false;
            if (rolls.get(index) + rolls.get(index + 1) > 10) {
                throw new IllegalArgumentException("A frame cannot knock down more than ten pins");
            }
            index += 2;
            if (rolls.get(index - 2) + rolls.get(index - 1) == 10) {
                if (index >= rolls.size()) return false;
                index++;
            }
        }
        return index == rolls.size();
    }
}
