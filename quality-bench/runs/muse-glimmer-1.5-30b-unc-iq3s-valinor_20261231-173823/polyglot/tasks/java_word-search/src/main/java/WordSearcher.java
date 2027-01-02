import java.util.*;
class WordSearcher {
    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        Map<String, Optional<WordLocation>> result=new HashMap<>();
        int[][] dirs={{0,1},{1,0},{1,1},{1,-1},{0,-1},{-1,0},{-1,1},{-1,-1}};
        for(String word: words){
            Optional<WordLocation> found=Optional.empty();
            outer:
            for(int r=0;r<grid.length;r++) for(int c=0;c<grid[r].length;c++){
                for(int[] d: dirs){
                    int endR=r+d[0]*(word.length()-1), endC=c+d[1]*(word.length()-1);
                    if(endR<0||endR>=grid.length||endC<0||endC>=grid[endR].length) continue;
                    boolean ok=true;
                    for(int k=0;k<word.length();k++) if(grid[r+d[0]*k][c+d[1]*k]!=word.charAt(k)){ ok=false; break; }
                    if(ok){ found=Optional.of(new WordLocation(new Pair(c,r), new Pair(endC,endR))); break outer; }
                }
            }
            result.put(word, found);
        }
        return result;
    }
}