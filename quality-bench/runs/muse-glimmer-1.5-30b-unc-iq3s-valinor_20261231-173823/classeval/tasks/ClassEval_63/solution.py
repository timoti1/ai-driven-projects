import re
from collections import Counter
class NLPDataProcessor2:
    def process_data(self, string_list):
        return [[w.lower() for w in re.findall(r'\w+', s)] for s in string_list]
    def calculate_word_frequency(self, words_list):
        return Counter(w for sub in words_list for w in sub)
    def process(self, string_list): return self.calculate_word_frequency(self.process_data(string_list))
