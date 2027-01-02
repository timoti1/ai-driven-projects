import re
from collections import Counter


class NLPDataProcessor2:

    def process_data(self, string_list):
        """
        Split each string into a list of words.
        """
        return [re.findall(r'\w+', text) for text in string_list]

    def calculate_word_frequency(self, words_list):
        """
        Calculate the frequency of each word in the list of words.
        """
        return Counter(words_list)

    def process(self, string_list):
        """
        Process the data and calculate the word frequency over all strings.
        """
        processed = self.process_data(string_list)
        all_words = [word for words in processed for word in words]
        return self.calculate_word_frequency(all_words)