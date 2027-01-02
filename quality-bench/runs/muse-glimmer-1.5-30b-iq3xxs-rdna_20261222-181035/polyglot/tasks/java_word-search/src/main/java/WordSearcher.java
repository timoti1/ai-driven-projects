import java.util.*;
class WordSearcher {
    Map<String, Optional<WordLocation>> search(final Set<String> words, final char[][] grid) {
        Map<String, Optional<WordLocation>> result=new HashMap<>();
        int[][] dirs={{0,1},{1,0},{1,1},{1,-1},{0,-1},{-1,0},{-1,-1},{-1,1}};
        for(String word: words){
            Optional<WordLocation> found=Optional.empty();
            outer:
            for(int r=0;r<grid.length;r++) for(int c=0;c<grid[0].length;c++){
                if(Character.toLowerCase(grid[r][c])!=Character.toLowerCase(word.charAt(0))) continue;
                for(int[] d: dirs){
                    int er=r+d[0]*(word.length()-1), ec=c+d[1]*(word.length()-1);
                    if(er<0||er>=grid.length||ec<0||ec>=grid[0].length) continue;
                    boolean ok=true;
                    for(int i=0;i<word.length();i++) if(Character.toLowerCase(grid[r+d[0]*i][c+d[1]*i])!=Character.toLowerCase(word.charAt(i))){ ok=false; break; }
                    if(ok){ found=Optional.of(new WordLocation(new Pair(r,c), new Pair(er,ec))); break outer; }
                }
            }
            result.put(word, found);
        }
        return result;
    }
}
