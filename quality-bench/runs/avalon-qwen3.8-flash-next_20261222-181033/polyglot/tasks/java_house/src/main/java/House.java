class House {

    private static final String[] ITEMS = {
        "the house that Jack built.",
        "the malt",
        "the rat",
        "the cat",
        "the dog",
        "the cow with the crumpled horn",
        "the maiden all forlorn",
        "the man all tattered and torn",
        "the priest all shaven and shorn",
        "the rooster that crowed in the morn",
        "the farmer sowing his corn",
        "the horse and the hound and the horn",
    };

    private static final String[] CONNECTORS = {
        "",
        "that lay in",
        "that ate",
        "that killed",
        "that worried",
        "that tossed",
        "that milked",
        "that kissed",
        "that married",
        "that woke",
        "that kept",
        "that belonged to",
    };

    String verse(int verse) {
        StringBuilder builder = new StringBuilder("This is " + ITEMS[verse - 1]);
        for (int index = verse - 1; index >= 1; index -= 1) {
            builder.append("\n").append(CONNECTORS[index]).append(" ").append(ITEMS[index - 1]);
        }
        return builder.toString();
    }

    String verses(int startVerse, int endVerse) {
        StringBuilder builder = new StringBuilder();
        for (int number = startVerse; number <= endVerse; number += 1) {
            if (builder.length() > 0) {
                builder.append("\n\n");
            }
            builder.append(verse(number));
        }
        return builder.toString();
    }

    String sing() {
        return verses(1, 12);
    }
}
