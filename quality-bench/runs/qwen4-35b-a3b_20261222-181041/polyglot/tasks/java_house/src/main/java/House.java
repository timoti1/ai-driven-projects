import java.util.ArrayList;
import java.util.List;

class House {

    private static final String[] NOUNS = {
        "house",
        "malt",
        "rat",
        "cat",
        "dog",
        "cow with the crumpled horn",
        "maiden all forlorn",
        "man all tattered and torn",
        "priest all shaven and shorn",
        "rooster that crowed in the morn",
        "farmer sowing his corn",
        "horse and the hound and the horn"
    };

    private static final String[] VERBS = {
        "",           // unused
        "lay in",
        "ate",
        "killed",
        "worried",
        "tossed",
        "milked",
        "kissed",
        "married",
        "woke",
        "kept",
        "belonged to"
    };

    String verse(int verse) {
        if (verse < 1 || verse > 12) {
            throw new IllegalArgumentException("Verse out of range.");
        }
        if (verse == 1) {
            return "This is the house that Jack built.";
        }
        StringBuilder sb = new StringBuilder();
        sb.append("This is the ").append(NOUNS[verse - 1]).append("\n");
        for (int k = verse; k >= 2; k--) {
            sb.append("that ").append(VERBS[k]).append(" ").append(NOUNS[k - 1]).append("\n");
        }
        sb.append("that lay in the house that Jack built.");
        return sb.toString();
    }

    String verses(int startVerse, int endVerse) {
        StringBuilder sb = new StringBuilder();
        for (int v = startVerse; v <= endVerse; v++) {
            if (v > startVerse) {
                sb.append("\n\n");
            }
            sb.append(verse(v));
        }
        return sb.toString();
    }

    String sing() {
        return verses(1, 12);
    }

}