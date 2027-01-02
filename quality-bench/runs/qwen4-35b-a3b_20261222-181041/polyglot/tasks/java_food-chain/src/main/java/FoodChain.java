class FoodChain {

    private static final String[] ANIMALS = {
        "fly", "spider", "bird", "cat", "dog", "goat", "cow", "horse"
    };

    private static final String[] INTRODUCTIONS = {
        "I know an old lady who swallowed a fly.\n",
        "I know an old lady who swallowed a spider.\nIt wriggled and jiggled and tickled inside her.\n",
        "I know an old lady who swallowed a bird.\nHow absurd to swallow a bird!\n",
        "I know an old lady who swallowed a cat.\nImagine that, to swallow a cat!\n",
        "I know an old lady who swallowed a dog.\nWhat a hog, to swallow a dog!\n",
        "I know an old lady who swallowed a goat.\nJust opened her throat and swallowed a goat!\n",
        "I know an old lady who swallowed a cow.\nI don't know how she swallowed a cow!\n",
        "I know an old lady who swallowed a horse.\nShe's dead, of course!\n"
    };

    String verse(int verse) {
        if (verse < 1 || verse > 8) {
            throw new IllegalArgumentException("Verse out of range.");
        }
        StringBuilder sb = new StringBuilder();
        sb.append(INTRODUCTIONS[verse - 1]);
        if (verse == 8) {
            return sb.toString();
        }
        for (int i = verse; i >= 2; i--) {
            String swallower = ANIMALS[i - 1];
            String caught = ANIMALS[i - 2];
            if (caught.equals("spider")) {
                sb.append("She swallowed the ").append(swallower)
                  .append(" to catch the spider that wriggled and jiggled and tickled inside her.\n");
            } else {
                sb.append("She swallowed the ").append(swallower)
                  .append(" to catch the ").append(caught).append(".\n");
            }
        }
        sb.append("I don't know why she swallowed the fly. Perhaps she'll die.\n");
        return sb.toString();
    }

    String verses(int startVerse, int endVerse) {
        StringBuilder sb = new StringBuilder();
        for (int v = startVerse; v <= endVerse; v++) {
            sb.append(verse(v));
            if (v < endVerse) {
                sb.append("\n");
            }
        }
        return sb.toString();
    }

}