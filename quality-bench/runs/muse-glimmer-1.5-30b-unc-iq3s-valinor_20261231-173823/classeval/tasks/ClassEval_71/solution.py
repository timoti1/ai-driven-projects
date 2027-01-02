class PushBoxGame:
    def __init__(self, map): self.map=map; self.player_row=0; self.player_col=0; self.targets=[]; self.boxes=[]; self.target_count=0; self.is_game_over=False; self.init_game()
    def init_game(self):
        for i,row in enumerate(self.map):
            for j,ch in enumerate(row):
                if ch=='P': self.player_row,self.player_col=i,j
                elif ch=='T': self.targets.append((i,j))
                elif ch=='B': self.boxes.append((i,j))
        self.target_count=len(self.targets)
    def check_win(self):
        self.is_game_over=all(b in self.targets for b in self.boxes) and len(self.boxes)==self.target_count
        return self.is_game_over
    def move(self, direction):
        d={'up':(-1,0),'down':(1,0),'left':(0,-1),'right':(0,1)}.get(direction)
        if not d: return False
        nr,nc=self.player_row+d[0],self.player_col+d[1]
        if self.map[nr][nc]=='#' or self.map[nr][nc]=='W': return False
        if (nr,nc) in self.boxes:
            br,bc=nr+d[0],nc+d[1]
            if self.map[br][bc] in '#W' or (br,bc) in self.boxes: return False
            self.boxes.remove((nr,nc)); self.boxes.append((br,bc))
        self.player_row,self.player_col=nr,nc; self.check_win(); return True
