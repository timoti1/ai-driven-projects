import re
from collections import Counter


class NLPDataProcessor2:
    def process_data(self, string_list):
        words = []
        for string in string_list:
            words.extend(re.findall(r'\b\w+\b', string.lower()))
        return words

    def calculate_word_frequency(self, words_list):
        return Counter(words_list)

    def process(self, string_list):
        return self.calculate_word_frequency(self.process_data(string_list))
