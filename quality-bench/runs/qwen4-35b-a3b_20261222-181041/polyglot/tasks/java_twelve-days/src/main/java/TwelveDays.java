class TwelveDays {

    private static final String[] ORDINALS = {
        "first", "second", "third", "fourth", "fifth", "sixth",
        "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth"
    };

    private static final String[] NUMBERS = {
        "a", "two", "three", "four", "five", "six",
        "seven", "eight", "nine", "ten", "eleven", "twelve"
    };

    private static final String[] GIFTS = {
        "Partridge in a Pear Tree",
        "Turtle Doves",
        "French Hens",
        "Calling Birds",
        "Gold Rings",
        "Geese-a-Laying",
        "Swans-a-Swimming",
        "Maids-a-Milking",
        "Ladies Dancing",
        "Lords-a-Leaping",
        "Pipers Piping",
        "Drummers Drumming"
    };

    private static String pluralize(String gift) {
        if (gift.equals("Turtle Doves") || gift.equals("French Hens")
                || gift.equals("Calling Birds") || gift.equals("Geese-a-Laying")
                || gift.equals("Swans-a-Swimming") || gift.equals("Maids-a-Milking")
                || gift.equals("Ladies Dancing") || gift.equals("Lords-a-Leaping")
                || gift.equals("Pipers Piping") || gift.equals("Drummers Drumming")) {
            return gift;
        }
        return gift + "s";
    }

    String verse(int verseNumber) {
        if (verseNumber < 1 || verseNumber > 12) {
            throw new IllegalArgumentException("Verse out of range.");
        }
        StringBuilder sb = new StringBuilder();
        sb.append("On the ").append(ORDINALS[verseNumber - 1])
          .append(" day of Christmas my true love gave to me: ");
        for (int i = verseNumber - 1; i >= 0; i--) {
            if (i < verseNumber - 1) {
                sb.append(", and ");
            }
            String gift = NUMBERS[i] + " " + (i == 0 ? GIFTS[0] : pluralize(GIFTS[i]));
            sb.append(gift);
        }
        sb.append(".");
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