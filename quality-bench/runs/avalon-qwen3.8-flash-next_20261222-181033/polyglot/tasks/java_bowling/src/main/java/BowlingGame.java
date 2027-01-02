import java.util.ArrayList;
import java.util.List;

class BowlingGame {

    private final List<Integer> rolls = new ArrayList<>();

    void roll(int pins) {
        if (pins < 0) {
            throw new IllegalArgumentException("Negative roll is invalid");
        }
        if (pins > 10) {
            throw new IllegalArgumentException("Pin count exceeds pins on the lane");
        }
        if (isGameOver()) {
            throw new IllegalArgumentException("Cannot roll after game is over");
        }
        validatePinCount(pins);
        rolls.add(pins);
    }

    int score() {
        if (!isGameOver()) {
            throw new IllegalArgumentException("Score cannot be taken until the end of the game");
        }
        int total = 0;
        int index = 0;
        for (int frame = 0; frame < 10; frame += 1) {
            int first = rolls.get(index);
            if (first == 10) {
                total += 10 + rolls.get(index + 1) + rolls.get(index + 2);
                index += 1;
            } else {
                int second = rolls.get(index + 1);
                if (first + second == 10) {
                    total += 10 + rolls.get(index + 2);
                } else {
                    total += first + second;
                }
                index += 2;
            }
        }
        return total;
    }

    private boolean isGameOver() {
        int index = 0;
        for (int frame = 0; frame < 9; frame += 1) {
            if (index >= rolls.size()) {
                return false;
            }
            if (rolls.get(index) == 10) {
                index += 1;
            } else {
                if (index + 1 >= rolls.size()) {
                    return false;
                }
                index += 2;
            }
        }
        // Frames one to nine are complete; index points at the tenth frame.
        if (index + 1 >= rolls.size()) {
            return false;
        }
        int first = rolls.get(index);
        int second = rolls.get(index + 1);
        if (first == 10 || first + second == 10) {
            return rolls.size() >= index + 3;
        }
        return true;
    }

    private void validatePinCount(int pins) {
        int index = 0;
        int frame = 0;
        while (frame < 9) {
            if (index >= rolls.size()) {
                break;
            }
            if (rolls.get(index) == 10) {
                index += 1;
                frame += 1;
            } else {
                if (index + 1 >= rolls.size()) {
                    break;
                }
                index += 2;
                frame += 1;
            }
        }
        if (frame < 9) {
            // Frames one to nine: a second roll may not exceed ten pins.
            if (index < rolls.size() && rolls.get(index) + pins > 10) {
                throw new IllegalArgumentException("Pin count exceeds pins on the lane");
            }
            return;
        }
        // The tenth frame allows bonus rolls.
        int played = rolls.size() - index;
        if (played == 0) {
            return;
        }
        int first = rolls.get(index);
        if (played == 1) {
            if (first != 10 && first + pins > 10) {
                throw new IllegalArgumentException("Pin count exceeds pins on the lane");
            }
            return;
        }
        int second = rolls.get(index + 1);
        if (first == 10 && second != 10 && second + pins > 10) {
            throw new IllegalArgumentException("Pin count exceeds pins on the lane");
        }
    }
}
