import random


class MusicPlayer:
    def __init__(self):
        self.playlist = []
        self.current_song = None
        self.volume = 50

    def add_song(self, song):
        self.playlist.append(song)

    def remove_song(self, song):
        if song in self.playlist:
            self.playlist.remove(song)
            if self.current_song == song:
                self.current_song = None

    def play(self):
        return self.current_song if self.current_song in self.playlist else False

    def stop(self):
        if self.current_song is None:
            return False
        self.current_song = None
        return True

    def switch_song(self):
        if self.current_song not in self.playlist:
            return False
        index = self.playlist.index(self.current_song)
        if index + 1 >= len(self.playlist):
            return False
        self.current_song = self.playlist[index + 1]
        return True

    def previous_song(self):
        if self.current_song not in self.playlist:
            return False
        index = self.playlist.index(self.current_song)
        if index == 0:
            return False
        self.current_song = self.playlist[index - 1]
        return True

    def set_volume(self, volume):
        if not 0 <= volume <= 100:
            return False
        self.volume = volume
        return True

    def shuffle(self):
        if not self.playlist:
            return False
        random.shuffle(self.playlist)
        return True
