
import re
from collections import Counter
class NLPDataProcessor2:
    def process_data(self, string_list):
        return [re.findall(r'\b\w+\b', s.lower()) for s in string_list]
    def calculate_word_frequency(self, words_list):
        cnt=Counter()
        for wl in words_list: cnt.update(wl)
        return dict(cnt)
    def process(self, string_list):
        return self.calculate_word_frequency(self.process_data(string_list))
