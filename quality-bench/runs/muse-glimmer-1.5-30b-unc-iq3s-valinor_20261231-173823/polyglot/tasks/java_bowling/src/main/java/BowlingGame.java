import java.util.*;
class BowlingGame {
    private List<Integer> rolls=new ArrayList<>(); private boolean over;
    void roll(int pins) {
        if(over) throw new IllegalStateException("game over");
        if(pins<0||pins>10) throw new IllegalArgumentException("pins");
        int idx=0,frame=0;
        while(frame<9){ if(idx>=rolls.size()) break; if(rolls.get(idx)==10) idx++; else { if(idx+1>=rolls.size()) break; idx+=2; } frame++; }
        if(frame>=9){ List<Integer> t=rolls.subList(idx,rolls.size()); if(t.size()>=3) throw new IllegalStateException("game over"); if(t.size()==2&&t.get(0)!=10&&t.get(0)+t.get(1)<10) throw new IllegalStateException("game over"); if(t.size()==1&&t.get(0)!=10&&t.get(0)+pins>10) throw new IllegalArgumentException("pins"); if(t.size()==2&&t.get(0)==10&&t.get(1)!=10&&t.get(1)+pins>10) throw new IllegalArgumentException("pins"); }
        else { List<Integer> cur=rolls.subList(idx,rolls.size()); if(cur.size()==1&&cur.get(0)!=10&&cur.get(0)+pins>10) throw new IllegalArgumentException("pins"); }
        rolls.add(pins);
        int idx2=0,frame2=0; while(frame2<9){ if(idx2>=rolls.size()) break; if(rolls.get(idx2)==10) idx2++; else { if(idx2+1>=rolls.size()) break; idx2+=2; } frame2++; }
        if(frame2>=9){ List<Integer> t=rolls.subList(idx2,rolls.size()); if(t.size()>=3||(t.size()==2&&t.get(0)!=10&&t.get(0)+t.get(1)<10)) over=true; }
    }
    int score() { if(!over) throw new IllegalStateException("incomplete"); int total=0,idx=0; for(int f=0;f<9;f++){ if(rolls.get(idx)==10){ total+=10+rolls.get(idx+1); idx++; } else { total+=rolls.get(idx)+rolls.get(idx+1); idx+=2; } } for(int i=idx;i<rolls.size();i++) total+=rolls.get(i); return total; }
}