
class PushBoxGame:
    def __init__(self, map):
        self.map=map; self.player_row=0; self.player_col=0; self.targets=[]; self.boxes=[]; self.target_count=0; self.is_game_over=False; self.init_game()
    def init_game(self):
        # map: list of strings / lists. Symbols guess: '@' player, '$' box, '*' box on target, '.' target, '#' wall, ' ' floor
        self.targets=[]; self.boxes=[]
        for r,row in enumerate(self.map):
            for c,ch in enumerate(row):
                if ch=='@': self.player_row,self.player_col=r,c
                elif ch in ('$','*'): self.boxes.append((r,c))
                if ch in ('.','*'): self.targets.append((r,c))
        self.target_count=len(self.targets); self.is_game_over=False
    def check_win(self):
        self.is_game_over=all((r,c) in self.targets for r,c in self.boxes) and len(self.boxes)==len(self.targets) and len(self.targets)>0
        return self.is_game_over
    def move(self, direction):
        dr,dc={'up':(-1,0),'down':(1,0),'left':(0,-1),'right':(0,1)}.get(direction,(0,0))
        nr,nc=self.player_row+dr,self.player_col+dc
        if (nr,nc) in self.boxes:
            br,bc=nr+dr,nc+dc
            if (br,bc) not in self.boxes and self._walkable(br,bc):
                self.boxes.remove((nr,nc)); self.boxes.append((br,bc))
                self.player_row,self.player_col=nr,nc
        elif self._walkable(nr,nc):
            self.player_row,self.player_col=nr,nc
        return self.check_win()
    def _walkable(self,r,c):
        if not (0<=r<len(self.map) and 0<=c<len(self.map[r])): return False
        return self.map[r][c] not in ('#',)
