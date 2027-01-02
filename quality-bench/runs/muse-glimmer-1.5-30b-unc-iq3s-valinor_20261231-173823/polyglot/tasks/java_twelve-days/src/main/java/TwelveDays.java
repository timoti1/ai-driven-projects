class TwelveDays {
    String verse(int verseNumber) {
        String[] gifts={"a partridge in a pear tree","two turtle doves","three French hens","four calling birds","five golden rings","six geese a-laying","seven swans a-swimming","eight maids a-milking","nine ladies dancing","ten lords a-leaping","eleven pipers piping","twelve drummers drumming"};
        String[] ord={"first","second","third","fourth","fifth","sixth","seventh","eighth","ninth","tenth","eleventh","twelfth"};
        StringBuilder parts=new StringBuilder();
        for(int j=verseNumber;j>=1;j--){ if(j>1) parts.append(", "); parts.append(j==1?"a partridge in a pear tree":j+" "+gifts[j-1]); }
        return "On the "+ord[verseNumber-1]+" day of Christmas my true love gave to me: "+parts+".";
    }
    String verses(int startVerse, int endVerse) { StringBuilder sb=new StringBuilder(); for(int i=startVerse;i<=endVerse;i++){ if(i>startVerse) sb.append("\n"); sb.append(verse(i)); } return sb.toString(); }
    String sing() { return verses(1,12); }
}