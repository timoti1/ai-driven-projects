# This class is an automatic guitar simulator that can interpret and play based on the input guitar sheet music.

class AutomaticGuitarSimulator:
    def __init__(self, text) -> None:
        """
        Initialize the score to be played.
        """
        self.play_text = text

    def interpret(self, display=False):
        """
        Interpret the music score to be played.
        """
        play_list = []
        if not self.play_text or not self.play_text.strip():
            return play_list
        for token in self.play_text.split():
            chord = ''.join(c for c in token if c.isalpha())
            tune = ''.join(c for c in token if c.isdigit())
            if chord or tune:
                play_list.append({'Chord': chord, 'Tune': tune})
                if display:
                    self.display(chord, tune)
        return play_list

    def display(self, key, value):
        """
        Print out chord and play tune with the standard format.
        """
        line = 'Normal Guitar Playing -- Chord: %s, Play Tune: %s' % (key, value)
        print(line)
        return line