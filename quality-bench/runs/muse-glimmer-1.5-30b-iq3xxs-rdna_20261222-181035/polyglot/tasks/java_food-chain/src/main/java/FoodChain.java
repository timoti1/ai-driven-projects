
class FoodChain {
    private static final String[][] animals={{"fly",""},{"spider","It wriggled and jiggled and tickled inside her."},{"bird","How absurd to swallow a bird!"},{"cat","Imagine that, to swallow a cat!"},{"dog","What a hog, to swallow a dog!"},{"goat","Just opened her throat and swallowed a goat!"},{"cow","I don't know how she swallowed a cow!"},{"horse",""}};
    String verse(int v){
        int idx=v-1; StringBuilder sb=new StringBuilder();
        sb.append("I know an old lady who swallowed a ").append(animals[idx][0]).append(".");
        if(!animals[idx][1].isEmpty()) sb.append("\n").append(animals[idx][1]);
        if(idx==7){ sb.append("\nShe only swallowed the horse!\nShe'd never do it again!"); return sb.toString(); }
        for(int j=idx;j>0;j--){
            sb.append("\nShe swallowed the ").append(animals[j][0]).append(" to catch the ").append(animals[j-1][0]);
            if(j-1==1) sb.append(" that wriggled and jiggled and tickled inside her");
            sb.append(".");
        }
        sb.append("\nI don't know why she swallowed the fly. Perhaps she'll die.");
        return sb.toString();
    }
    String verses(int s,int e){ StringBuilder sb=new StringBuilder(); for(int i=s;i<=e;i++){ if(i>s) sb.append("\n\n"); sb.append(verse(i)); } return sb.toString(); }
}
