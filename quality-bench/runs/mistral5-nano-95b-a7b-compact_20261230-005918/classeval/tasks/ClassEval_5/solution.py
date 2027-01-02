import re


class AutomaticGuitarSimulator:
    """Interpret chord-and-tune tokens from a guitar score."""

    def __init__(self, text):
        self.play_text = text

    def interpret(self, display=False):
        tokens = self.play_text.split()
        result = []
        for token in tokens:
            match = re.fullmatch(r"([A-Za-z]+)(\d+)", token)
            if match:
                result.append({"Chord": match.group(1), "Tune": match.group(2)})
        if display:
            for item in result:
                self.display(item["Chord"], item["Tune"])
        return result

    def display(self, key, value):
        text = f"Normal Guitar Playing -- Chord: {key}, Play Tune: {value}"
        print(text)
        return text
