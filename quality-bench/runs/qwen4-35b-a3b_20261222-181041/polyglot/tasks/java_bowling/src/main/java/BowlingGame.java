class BowlingGame {

    private final java.util.List<Integer> rolls = new java.util.ArrayList<>();

    void roll(int pins) {
        if (pins < 0 || pins > 10) {
            throw new IllegalArgumentException("Invalid roll.");
        }
        rolls.add(pins);
    }

    int score() {
        int[] scores = rolls.stream().mapToInt(Integer::intValue).toArray();
        int total = 0;
        int index = 0;
        for (int frame = 0; frame < 10; frame++) {
            if (scores[index] == 10) { // strike
                total += 10 + scores[index + 1] + scores[index + 2];
                index += 1;
            } else if (scores[index] + scores[index + 1] == 10) { // spare
                total += 10 + scores[index + 2];
                index += 2;
            } else {
                total += scores[index] + scores[index + 1];
                index += 2;
            }
        }
        return total;
    }

}