import random


class MusicPlayer:
    """
    This is a class as a music player that provides to play, stop, add songs, remove songs, set volume, shuffle, and switch to the next or previous song.
    """

    def __init__(self):
        """
        Initializes the music player with an empty playlist, no current song, and a default volume of 50.
        """
        self.playlist = []
        self.current_song = None
        self.volume = 50

    def add_song(self, song):
        """
        Adds a song to the playlist.
        """
        self.playlist.append(song)

    def remove_song(self, song):
        """
        Removes a song from the playlist.
        """
        if song in self.playlist:
            self.playlist.remove(song)
            if self.current_song == song:
                self.current_song = None

    def play(self):
        """
        Plays the current song. Returns False if there is no current song.
        """
        if self.current_song is None:
            return False
        return self.current_song

    def stop(self):
        """
        Stops the current song. Returns True if a song was stopped.
        """
        if self.current_song is None:
            return False
        self.current_song = None
        return True

    def switch_song(self):
        """
        Switches to the next song in the playlist.
        """
        if self.current_song is None:
            if self.playlist:
                self.current_song = self.playlist[0]
                return True
            return False
        if self.current_song not in self.playlist:
            return False
        idx = self.playlist.index(self.current_song)
        if idx + 1 < len(self.playlist):
            self.current_song = self.playlist[idx + 1]
            return True
        return False

    def previous_song(self):
        """
        Switches to the previous song in the playlist.
        """
        if self.current_song is None:
            if self.playlist:
                self.current_song = self.playlist[-1]
                return True
            return False
        if self.current_song not in self.playlist:
            return False
        idx = self.playlist.index(self.current_song)
        if idx - 1 >= 0:
            self.current_song = self.playlist[idx - 1]
            return True
        return False

    def set_volume(self, volume):
        """
        Sets the volume of the music player if it is between 0 and 100.
        """
        if not isinstance(volume, (int, float)) or volume < 0 or volume > 100:
            return False
        self.volume = volume
        return True

    def shuffle(self):
        """
        Shuffles the playlist. Returns False if the playlist is empty.
        """
        if not self.playlist:
            return False
        random.shuffle(self.playlist)
        return True