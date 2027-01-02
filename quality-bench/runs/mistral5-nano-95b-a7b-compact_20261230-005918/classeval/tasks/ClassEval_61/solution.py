import random


class MusicPlayer:
    """Playlist and playback controls."""

    def __init__(self):
        self.playlist = []
        self.current_song = None
        self.volume = 50

    def add_song(self, song):
        self.playlist.append(song)
        return True

    def remove_song(self, song):
        if song not in self.playlist:
            return False
        self.playlist.remove(song)
        if self.current_song == song:
            self.current_song = None
        return True

    def play(self):
        if self.current_song is None or self.current_song not in self.playlist:
            return False
        return self.current_song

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
