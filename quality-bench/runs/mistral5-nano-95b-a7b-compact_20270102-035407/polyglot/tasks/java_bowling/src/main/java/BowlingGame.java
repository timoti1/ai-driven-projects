import java.util.ArrayList;
import java.util.List;

class BowlingGame {
    private final List<Integer> rolls = new ArrayList<>();

    void roll(int pins) {
        if (pins < 0 || pins > 10) throw new IllegalArgumentException("invalid number of pins");
        if (isComplete()) throw new IllegalStateException("game is already complete");
        rolls.add(pins);
        validatePrefix();
    }

    private boolean isComplete() {
        int frame = 0, i = 0;
        while (frame < 10 && i < rolls.size()) {
            if (frame == 9) {
                int first = rolls.get(i++);
                if (first == 10) {
                    if (i >= rolls.size()) return false;
                    int second = rolls.get(i++);
                    if (second == 10) {
                        if (i >= rolls.size()) return false;
                        i++;
                    } else if (second + rolls.get(i - 1) < 10) {
                        if (i >= rolls.size()) return false;
                        i++;
                    }
                } else {
                    if (i >= rolls.size()) return false;
                    int second = rolls.get(i++);
                    if (first + second == 10) {
                        if (i >= rolls.size()) return false;
                        i++;
                    }
                }
                frame++;
            } else {
                int first = rolls.get(i++);
                if (first == 10) frame++;
                else {
                    if (i >= rolls.size()) return false;
                    i++; frame++;
                }
            }
        }
        return frame == 10 && i == rolls.size();
    }

    private void validatePrefix() {
        int frame = 0, i = 0;
        while (frame < 9 && i < rolls.size()) {
            int first = rolls.get(i);
            if (first == 10) { i++; frame++; continue; }
            if (i + 1 >= rolls.size()) return;
            int second = rolls.get(i + 1);
            if (first + second > 10) throw new IllegalArgumentException("too many pins");
            i += 2; frame++;
        }
        if (frame == 9 && i < rolls.size()) {
            int first = rolls.get(i);
            if (first == 10) return;
            if (i + 1 < rolls.size() && first + rolls.get(i + 1) > 10) throw new IllegalArgumentException("too many pins");
        }
    }

    int score() {
        if (!isComplete()) throw new IllegalStateException("game is not complete");
        int total = 0, i = 0;
        for (int frame = 0; frame < 10; frame++) {
            if (frame < 9) {
                int first = rolls.get(i);
                if (first == 10) {
                    total += 10 + rolls.get(i + 1) + rolls.get(i + 2); i++;
                } else {
                    int second = rolls.get(i + 1);
                    total += first + second + (first + second == 10 ? rolls.get(i + 2) : 0);
                    i += 2;
                }
            } else {
                while (i < rolls.size()) total += rolls.get(i++);
            }
        }
        return total;
    }
}
