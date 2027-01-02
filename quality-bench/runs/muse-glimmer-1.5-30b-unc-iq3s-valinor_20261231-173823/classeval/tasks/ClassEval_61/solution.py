import random
class MusicPlayer:
    def __init__(self): self.playlist=[]; self.current_song=None; self.volume=50
    def add_song(self, song): self.playlist.append(song)
    def remove_song(self, song):
        if song in self.playlist: self.playlist.remove(song)
    def play(self): return self.current_song if self.current_song else False
    def stop(self):
        if self.current_song: self.current_song=None; return True
        return False
    def switch_song(self):
        if not self.playlist: return False
        if self.current_song in self.playlist: 
            idx=self.playlist.index(self.current_song)
            if idx+1>=len(self.playlist): return False
            self.current_song=self.playlist[idx+1]; return True
        self.current_song=self.playlist[0]; return True
    def previous_song(self):
        if self.current_song in self.playlist:
            idx=self.playlist.index(self.current_song)
            if idx==0: return False
            self.current_song=self.playlist[idx-1]; return True
        return False
    def set_volume(self, volume):
        if 0<=volume<=100: self.volume=volume; return True
        return False
    def shuffle(self):
        if not self.playlist: return False
        random.shuffle(self.playlist); return True
