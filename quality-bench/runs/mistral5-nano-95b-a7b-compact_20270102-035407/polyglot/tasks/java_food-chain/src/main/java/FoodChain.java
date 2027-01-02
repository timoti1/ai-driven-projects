class FoodChain {
    private static final String[] ANIMALS = {"fly","spider","bird","cat","dog","goat","cow","horse"};
    private static final String[] REACTIONS = {"I don't know why she swallowed the fly. Perhaps she'll die.","It wriggled and jiggled and tickled inside her.","How absurd to swallow a bird!","Imagine that, to swallow a cat!","What a hog, to swallow a dog!","Just opened her throat and swallowed a goat!","I don't know how she swallowed a cow!","She's dead, of course!"};
    String verse(int verse) {
        if (verse < 1 || verse > ANIMALS.length) throw new IllegalArgumentException("invalid verse");
        int index = verse - 1;
        StringBuilder result = new StringBuilder("I know an old lady who swallowed a " + ANIMALS[index] + ".\n" + REACTIONS[index]);
        if (index > 0 && index < ANIMALS.length - 1) {
            for (int current = index; current > 0; current--) {
                String caught = ANIMALS[current - 1];
                String suffix = caught.equals("spider") ? " that wriggled and jiggled and tickled inside her" : "";
                result.append("\nShe swallowed the ").append(ANIMALS[current]).append(" to catch the ").append(caught).append(suffix).append(".");
            }
            result.append("\nI don't know why she swallowed the fly. Perhaps she'll die.");
        }
        return result.toString();
    }
    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > ANIMALS.length || startVerse > endVerse) throw new IllegalArgumentException("invalid range");
        StringBuilder result = new StringBuilder();
        for (int i = startVerse; i <= endVerse; i++) { if (i > startVerse) result.append("\n\n"); result.append(verse(i)); }
        return result.toString();
    }
}
