
import random
class MusicPlayer:
    def __init__(self): self.playlist=[]; self.current_song=None; self.volume=50
    def add_song(self, song): self.playlist.append(song)
    def remove_song(self, song):
        if song in self.playlist: self.playlist.remove(song)
    def play(self): return self.current_song if self.current_song is not None else False
    def stop(self):
        if self.current_song is None: return False
        self.current_song=None; return True
    def switch_song(self):
        if self.current_song not in self.playlist: return False
        idx=self.playlist.index(self.current_song)
        if idx+1>=len(self.playlist): return False
        self.current_song=self.playlist[idx+1]; return True
    def previous_song(self):
        if self.current_song not in self.playlist: return False
        idx=self.playlist.index(self.current_song)
        if idx==0: return False
        self.current_song=self.playlist[idx-1]; return True
    def set_volume(self, volume):
        if 0<=volume<=100: self.volume=volume; return True
        return False
    def shuffle(self):
        if not self.playlist: return False
        random.shuffle(self.playlist); return True
