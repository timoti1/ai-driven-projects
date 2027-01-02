class FoodChain {
    String verse(int verse) {
        String[] animals={"fly","spider","bird","cat","dog","goat","cow","horse"};
        String[] second={null,"I don't know why she swallowed the fly. Perhaps she'll die.","It wriggled and jiggled and tickled inside her.","How absurd to swallow a bird!","Imagine that, to swallow a cat!","What a hog, to swallow a dog!","Just opened her throat and swallowed a goat!","I don't know how she swallowed a cow!","She's dead, of course!"};
        if(verse==8) return "I know an old lady who swallowed a horse.\nShe's dead, of course!";
        StringBuilder sb=new StringBuilder("I know an old lady who swallowed a "+animals[verse-1]+".");
        if(verse==1) sb.append("\nI don't know why she swallowed the fly. Perhaps she'll die.");
        else { sb.append("\n"+second[verse]); for(int k=verse;k>1;k--){ if(k==3) sb.append("\nShe swallowed the bird to catch the spider that wriggled and jiggled and tickled inside her."); else if(k==2) sb.append("\nShe swallowed the spider to catch the fly."); else sb.append("\nShe swallowed the "+animals[k-1]+" to catch the "+animals[k-2]+"."); } sb.append("\nI don't know why she swallowed the fly. Perhaps she'll die."); }
        return sb.toString();
    }
    String verses(int startVerse, int endVerse) { StringBuilder sb=new StringBuilder(); for(int i=startVerse;i<=endVerse;i++){ if(i>startVerse) sb.append("\n\n"); sb.append(verse(i)); } return sb.toString(); }
}