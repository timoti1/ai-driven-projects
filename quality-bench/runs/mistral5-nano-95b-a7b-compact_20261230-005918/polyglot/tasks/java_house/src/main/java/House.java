class House {
    private static final String[] OPENINGS = {
        "This is the house that Jack built.",
        "This is the malt",
        "This is the rat",
        "This is the cat",
        "This is the dog",
        "This is the cow with the crumpled horn",
        "This is the maiden all forlorn",
        "This is the man all tattered and torn",
        "This is the priest all shaven and shorn",
        "This is the rooster that crowed in the morn",
        "This is the farmer sowing his corn",
        "This is the horse and the hound and the horn"
    };
    private static final String[] ACTIONS = {
        "",
        "that lay in the house that Jack built.",
        "that ate the malt",
        "that killed the rat",
        "that worried the cat",
        "that tossed the dog",
        "that milked the cow with the crumpled horn",
        "that kissed the maiden all forlorn",
        "that married the man all tattered and torn",
        "that woke the priest all shaven and shorn",
        "that kept the rooster that crowed in the morn",
        "that belonged to the farmer sowing his corn"
    };

    String verse(int verse) {
        if (verse < 1 || verse > OPENINGS.length) {
            throw new IllegalArgumentException("Verse must be between 1 and 12");
        }
        final String[] clauses = new String[OPENINGS.length];
        clauses[0] = ACTIONS[1];
        for (int index = 2; index < OPENINGS.length; index++) {
            clauses[index - 1] = ACTIONS[index] + "\n" + clauses[index - 2];
        }
        final StringBuilder result = new StringBuilder(OPENINGS[verse - 1]);
        if (verse > 1) result.append('\n').append(clauses[verse - 2]);
        return result.toString();
    }

    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > OPENINGS.length || startVerse > endVerse) {
            throw new IllegalArgumentException("Invalid verse range");
        }
        final StringBuilder result = new StringBuilder();
        for (int verse = startVerse; verse <= endVerse; verse++) {
            if (verse > startVerse) result.append("\n\n");
            result.append(verse(verse));
        }
        return result.toString();
    }

    String sing() {
        return verses(1, OPENINGS.length);
    }
}
