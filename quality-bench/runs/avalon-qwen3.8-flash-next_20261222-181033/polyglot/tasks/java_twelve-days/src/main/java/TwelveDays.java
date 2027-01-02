class TwelveDays {

    private static final String[] ORDINALS = {
        "first", "second", "third", "fourth", "fifth", "sixth",
        "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth",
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
        "twelve Drummers Drumming",
    };

    String verse(int verseNumber) {
        StringBuilder builder = new StringBuilder(
            "On the " + ORDINALS[verseNumber - 1] + " day of Christmas my true love gave to me: ");
        for (int index = verseNumber - 1; index >= 1; index -= 1) {
            builder.append(GIFTS[index]).append(", ");
        }
        if (verseNumber > 1) {
            builder.append("and ").append(GIFTS[0]).append(".");
        } else {
            builder.append(GIFTS[0]).append(".");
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
