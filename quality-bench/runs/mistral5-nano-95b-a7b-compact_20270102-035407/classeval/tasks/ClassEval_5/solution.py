class AutomaticGuitarSimulator:
    def __init__(self, text) -> None:
        self.play_text = text

    def interpret(self, display=False):
        result = []
        for item in self.play_text.split():
            split = 0
            while split < len(item) and item[split].isalpha():
                split += 1
            if split == 0 or split == len(item):
                continue
            chord, tune = item[:split], item[split:]
            if not tune.isdigit():
                continue
            result.append({'Chord': chord, 'Tune': tune})
        if display:
            for entry in result:
                self.display(entry['Chord'], entry['Tune'])
        return result

    def display(self, key, value):
        text = f'Normal Guitar Playing -- Chord: {key}, Play Tune: {value}'
        print(text)
        return text
