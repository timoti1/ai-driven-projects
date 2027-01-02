
class TwelveDays {
    private static final String[] gifts={"a Partridge in a Pear Tree","two Turtle Doves","three French Hens","four Calling Birds","five Gold Rings","six Geese-a-Laying","seven Swans a-Swimming","eight Maids-a-Milking","nine Ladies Dancing","ten Lords-a-Leaping","eleven Pipers Piping","twelve Drummers Drumming"};
    private static final String[] ord={"","first","second","third","fourth","fifth","sixth","seventh","eighth","ninth","tenth","eleventh","twelfth"};
    String verse(int n){
        StringBuilder sb=new StringBuilder("On the "+ord[n]+" day of Christmas my true love gave to me: ");
        for(int i=n;i>=1;i--){
            if(i==1) sb.append(gifts[0]+".");
            else if(i==n) sb.append(gifts[i-1]+", ");
            else if(i==1) sb.append(" and "+gifts[0]+".");
            else sb.append(gifts[i-1]+", ");
            if(i==2) sb.append("and ");
        }
        return sb.toString();
    }
    String verses(int s,int e){ StringBuilder sb=new StringBuilder(); for(int i=s;i<=e;i++){ if(i>s) sb.append("\n"); sb.append(verse(i)); } return sb.toString(); }
    String sing(){ return verses(1,12); }
}
