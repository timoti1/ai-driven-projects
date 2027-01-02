class TwelveDays {
    private static final String[] DAYS = {"first","second","third","fourth","fifth","sixth","seventh","eighth","ninth","tenth","eleventh","twelfth"};
    private static final String[] GIFTS = {"a Partridge in a Pear Tree","two Turtle Doves","three French Hens","four Calling Birds","five Gold Rings","six Geese-a-Laying","seven Swans-a-Swimming","eight Maids-a-Milking","nine Ladies Dancing","ten Lords-a-Leaping","eleven Pipers Piping","twelve Drummers Drumming"};
    String verse(int verseNumber) {
        if (verseNumber < 1 || verseNumber > 12) throw new IllegalArgumentException("invalid verse");
        StringBuilder list = new StringBuilder();
        for (int i = verseNumber - 1; i >= 0; i--) {
            if (i == verseNumber - 1) list.append(GIFTS[i]);
            else if (i == 0) list.append(", and ").append(GIFTS[i]);
            else list.append(", ").append(GIFTS[i]);
        }
        return "On the " + DAYS[verseNumber - 1] + " day of Christmas my true love gave to me: " + list + ".";
    }
    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > 12 || startVerse > endVerse) throw new IllegalArgumentException("invalid range");
        StringBuilder result = new StringBuilder();
        for (int i = startVerse; i <= endVerse; i++) { if (i > startVerse) result.append("\n\n"); result.append(verse(i)); }
        return result.toString();
    }
    String sing() { return verses(1, 12); }
}
