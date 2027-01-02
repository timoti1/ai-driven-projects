class TwelveDays {
    private static final String[] ORDINALS = {
        "first", "second", "third", "fourth", "fifth", "sixth",
        "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"
    };
    private static final String[] GIFTS = {
        "a Partridge in a Pear Tree",
        "two Turtle Doves",
        "three French Hens",
        "four Calling Birds",
        "five Gold Rings",
        "six Geese-a-Laying",
        "seven Swans-a-Swimming",
        "eight Maids-a-Milking",
        "nine Ladies Dancing",
        "ten Lords-a-Leaping",
        "eleven Pipers Piping",
        "twelve Drummers Drumming"
    };

    String verse(int verseNumber) {
        if (verseNumber < 1 || verseNumber > GIFTS.length) {
            throw new IllegalArgumentException("Verse must be between 1 and 12");
        }
        final StringBuilder present = new StringBuilder();
        for (int gift = verseNumber; gift >= 1; gift--) {
            if (gift != verseNumber) present.append(", ");
            if (gift == 1 && verseNumber > 1) present.append("and ");
            present.append(GIFTS[gift - 1]);
        }
        return "On the " + ORDINALS[verseNumber - 1]
                + " day of Christmas my true love gave to me: " + present + ".";
    }

    String verses(int startVerse, int endVerse) {
        if (startVerse < 1 || endVerse > GIFTS.length || startVerse > endVerse) {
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
        return verses(1, GIFTS.length);
    }
}
