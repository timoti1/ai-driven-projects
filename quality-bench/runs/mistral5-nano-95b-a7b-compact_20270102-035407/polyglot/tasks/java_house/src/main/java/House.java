class House {
    private static final String[][] LINES = {
        {"This is the house that Jack built."},
        {"This is the malt", "that lay in the house that Jack built."},
        {"This is the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the man all tattered and torn", "that kissed the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the priest all shaven and shorn", "that married the man all tattered and torn", "that kissed the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the rooster that crowed in the morn", "that woke the priest all shaven and shorn", "that married the man all tattered and torn", "that kissed the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the farmer sowing his corn", "that kept the rooster that crowed in the morn", "that woke the priest all shaven and shorn", "that married the man all tattered and torn", "that kissed the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."},
        {"This is the horse and the hound and the horn", "that belonged to the farmer sowing his corn", "that kept the rooster that crowed in the morn", "that woke the priest all shaven and shorn", "that married the man all tattered and torn", "that kissed the maiden all forlorn", "that milked the cow with the crumpled horn", "that tossed the dog", "that worried the cat", "that killed the rat", "that ate the malt", "that lay in the house that Jack built."}
    };
    String verse(int verse) {
        if (verse < 1 || verse > LINES.length) throw new IllegalArgumentException("invalid verse");
        return String.join("\n", LINES[verse - 1]);
    }
    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > LINES.length || startVerse > endVerse) throw new IllegalArgumentException("invalid range");
        StringBuilder result = new StringBuilder();
        for (int i = startVerse; i <= endVerse; i++) { if (i > startVerse) result.append("\n\n"); result.append(verse(i)); }
        return result.toString();
    }
    String sing() { return verses(1, LINES.length); }
}
