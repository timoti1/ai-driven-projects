
class BowlingGame {
    private final java.util.List<Integer> rolls=new java.util.ArrayList<>();
    void roll(int pins) { rolls.add(pins); }
    int score() {
        int s=0, idx=0;
        for(int f=0;f<10;f++){
            if(f==9){ for(int i=idx;i<rolls.size();i++) s+=rolls.get(i); break; }
            if(rolls.get(idx)==10){ s+=10+rolls.get(idx+1)+rolls.get(idx+2); idx++; }
            else { s+=rolls.get(idx)+rolls.get(idx+1); if(rolls.get(idx)+rolls.get(idx+1)==10) s+=rolls.get(idx+2); idx+=2; }
        }
        return s;
    }
}
