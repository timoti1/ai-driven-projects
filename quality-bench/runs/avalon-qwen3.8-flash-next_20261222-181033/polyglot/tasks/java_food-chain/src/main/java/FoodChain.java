class FoodChain {

    private static final String[] ANIMALS = {
        "fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse",
    };

    private static final String[] REACTIONS = {
        "",
        "It wriggled and jiggled and tickled inside her.",
        "How absurd to swallow a bird!",
        "Imagine that, to swallow a cat!",
        "What a hog, to swallow a dog!",
        "Just opened her throat and swallowed a goat!",
        "I don't know how she swallowed a cow!",
        "She's dead, of course!",
    };

    private static final String SPIDER_TAIL =
        " that wriggled and jiggled and tickled inside her";

    String verse(int verseNumber) {
        int index = verseNumber - 1;
        StringBuilder builder = new StringBuilder();
        builder.append("I know an old lady who swallowed a ").append(ANIMALS[index]).append(".");
        if (!REACTIONS[index].isEmpty()) {
            builder.append("\n").append(REACTIONS[index]);
        }
        if (!ANIMALS[index].equals("horse")) {
            for (int position = index; position > 0; position -= 1) {
                String prey = ANIMALS[position - 1];
                String tail = prey.equals("spider") ? SPIDER_TAIL : "";
                builder.append("\nShe swallowed the ").append(ANIMALS[position])
                       .append(" to catch the ").append(prey).append(tail).append(".");
            }
            builder.append("\nI don't know why she swallowed the fly. Perhaps she'll die.");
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
}
