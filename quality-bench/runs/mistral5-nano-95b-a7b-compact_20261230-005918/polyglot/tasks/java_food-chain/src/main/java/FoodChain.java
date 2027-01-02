class FoodChain {
    private static final String[] ANIMALS = {
        "fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"
    };
    private static final String[] OPENINGS = {
        "I know an old lady who swallowed a fly.",
        "I know an old lady who swallowed a spider.",
        "It wriggled and jiggled and tickled inside her.",
        "I know an old lady who swallowed a bird.",
        "How absurd to swallow a bird!",
        "I know an old lady who swallowed a cat.",
        "Imagine that, to swallow a cat!",
        "I know an old lady who swallowed a dog.",
        "What a hog, to swallow a dog!",
        "I know an old lady who swallowed a goat.",
        "Just opened her throat and swallowed a goat!",
        "I know an old lady who swallowed a cow.",
        "I don't know how she swallowed a cow!",
        "I know an old lady who swallowed a horse.",
        "She's dead, of course!"
    };

    String verse(int verse) {
        if (verse < 1 || verse > ANIMALS.length) {
            throw new IllegalArgumentException("Verse must be between 1 and 8");
        }
        if (verse == 1) return OPENINGS[0] + "\nI don't know why she swallowed the fly. Perhaps she'll die.";
        if (verse == 8) return OPENINGS[13] + "\n" + OPENINGS[14];
        final StringBuilder result = new StringBuilder();
        final int opening = 2 * verse - 3;
        result.append(OPENINGS[opening]);
        if (verse >= 2 && verse <= 7) result.append('\n').append(OPENINGS[opening + 1]);
        for (int animal = verse - 1; animal >= 1; animal--) {
            result.append('\n').append("She swallowed the ").append(ANIMALS[animal])
                    .append(" to catch the ").append(ANIMALS[animal - 1]);
            if (animal - 1 == 1) {
                result.append(" that wriggled and jiggled and tickled inside her");
            }
            result.append('.');
        }
        result.append("\nI don't know why she swallowed the fly. Perhaps she'll die.");
        return result.toString();
    }

    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > ANIMALS.length || startVerse > endVerse) {
            throw new IllegalArgumentException("Invalid verse range");
        }
        final StringBuilder result = new StringBuilder();
        for (int verse = startVerse; verse <= endVerse; verse++) {
            if (verse > startVerse) result.append("\n\n");
            result.append(verse(verse));
        }
        return result.toString();
    }
}
