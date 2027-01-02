class Words2Numbers:
    def __init__(self):
        self.numwords = {}
        self.units = [
            'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight',
            'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen',
            'sixteen', 'seventeen', 'eighteen', 'nineteen',
        ]
        self.tens = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
        self.scales = ['hundred', 'thousand', 'million', 'billion', 'trillion']
        self.numwords['and'] = (1, 0)
        for idx, word in enumerate(self.units):
            self.numwords[word] = (1, idx)
        for idx, word in enumerate(self.tens):
            self.numwords[word] = (1, idx * 10)
        for idx, word in enumerate(self.scales):
            self.numwords[word] = (10 ** (idx * 3 or 2), 0)
        self.ordinal_words = {'first': 1, 'second': 2, 'third': 3, 'fifth': 5, 'eighth': 8, 'ninth': 9, 'twelfth': 12}
        self.ordinal_endings = [('ieth', 'y'), ('th', '')]

    def _normalize_ordinal(self, word):
        if word in self.ordinal_words:
            return self.units[self.ordinal_words[word]]
        for ending, replacement in self.ordinal_endings:
            if word.endswith(ending):
                candidate = word[:-len(ending)] + replacement
                if candidate in self.numwords:
                    return candidate
        return word

    def text2int(self, textnum):
        words = textnum.lower().replace('-', ' ').split()
        total = 0
        current = 0
        for original in words:
            word = self._normalize_ordinal(original)
            if word not in self.numwords or word == 'hundred':
                if word == 'hundred':
                    current = max(1, current) * 100
                continue
            multiplier, value = self.numwords[word]
            if word in self.scales and word != 'hundred':
                total += current * multiplier
                current = 0
            else:
                current += value
        return str(total + current)

    def is_valid_input(self, textnum):
        words = textnum.lower().split()
        return bool(words) and all(
            word in self.numwords or word in self.ordinal_words for word in words
        )
