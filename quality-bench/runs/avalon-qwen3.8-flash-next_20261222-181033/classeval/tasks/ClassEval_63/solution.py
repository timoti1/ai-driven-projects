import re
from collections import Counter


class NLPDataProcessor2:
    """Processes text data and counts word frequencies."""

    def process_data(self, string_list):
        """Clean each string: drop punctuation, lowercase and split into words.

        :param string_list: a list of strings
        :return: a list of word lists (one list per input string)
        """
        results = []
        for string in (string_list or []):
            if not isinstance(string, str):
                results.append(list(string))
                continue
            cleaned = re.sub(r'[^\w\s]', ' ', string)
            results.append([word for word in cleaned.lower().split() if word])
        return results

    def calculate_word_frequency(self, words_list):
        """Count how often each word occurs.

        :param words_list: a list of words (or a list of word lists)
        :return: a dict with the word counts (or a list of dicts for a list of lists)
        """
        words_list = words_list or []
        if words_list and isinstance(words_list[0], (list, tuple)):
            return [dict(Counter(words)) for words in words_list]
        return dict(Counter(words_list))

    def process(self, string_list):
        """Clean the data and count word frequencies.

        :param string_list: a list of strings
        :return: word frequencies of the cleaned data
        """
        processed = self.process_data(string_list)
        return [dict(Counter(words)) for words in processed]
