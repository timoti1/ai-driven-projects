import re
from collections import Counter


class NLPDataProcessor2:
    """Tokenize text and calculate word frequencies."""

    def process_data(self, string_list):
        result = []
        for string in string_list:
            result.extend(re.findall(r"\b\w+\b", string.lower()))
        return result

    def calculate_word_frequency(self, words_list):
        if words_list and isinstance(words_list[0], (list, tuple)):
            words_list = [word for group in words_list for word in group]
        return dict(Counter(words_list))

    def process(self, string_list):
        return self.calculate_word_frequency(self.process_data(string_list))
