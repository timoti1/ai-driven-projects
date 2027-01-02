class AutomaticGuitarSimulator:
    """
    This class is an automatic guitar simulator that can interpret and play
    based on the input guitar sheet music.
    """

    def __init__(self, text) -> None:
        """
        Initialize the score to be played
        :param text:str, score to be played
        """
        self.play_text = text

    def interpret(self, display=False):
        """
        Interpret the music score to be played
        :param display:Bool, representing whether to print the interpreted score
        :return: list of dict, The dict includes two fields, Chord and Tune, which are letters and numbers, respectively. If the input is empty or contains only whitespace, an empty list is returned.
        >>> context = AutomaticGuitarSimulator("C53231323 Em43231323 F43231323 G63231323")
        >>> play_list = context.interpret(display = False)
        [{'Chord': 'C', 'Tune': '53231323'}, {'Chord': 'Em', 'Tune': '43231323'}, {'Chord': 'F', 'Tune': '43231323'}, {'Chord': 'G', 'Tune': '63231323'}]

        """
        play_list = []
        text = self.play_text if self.play_text is not None else ''
        if not isinstance(text, str) or not text.strip():
            return play_list

        for token in text.split():
            chord = ''
            index = 0
            while index < len(token) and not token[index].isdigit():
                chord += token[index]
                index += 1
            tune = token[index:]
            play_list.append({'Chord': chord, 'Tune': tune})
            if display:
                self.display(chord, tune)
        return play_list

    def display(self, key, value):
        """
        Print out chord and play tune with following format: Normal Guitar Playing -- Chord: %s, Play Tune: %s
        :param key:str, chord
        :param value:str, play tune
        :return: str
        >>> context = AutomaticGuitarSimulator("C53231323 Em43231323 F43231323 G63231323")
        >>> context.display("C", "53231323")
        Normal Guitar Playing -- Chord: C, Play Tune: 53231323

        """
        message = 'Normal Guitar Playing -- Chord: %s, Play Tune: %s' % (key, value)
        print(message)
        return message
