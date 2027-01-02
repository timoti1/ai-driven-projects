import re
import string


class LongestWord:
    def __init__(self):
        self.word_list = []

    def add_word(self, word):
        self.word_list.append(word)

    def find_longest_word(self, sentence):
        if not self.word_list:
            return ''
        words = re.findall(r"[^\s" + re.escape(string.punctuation) + r"]+", sentence)
        longest = ''
        for word in words:
            matches = word in self.word_list or any(word in listed for listed in self.word_list)
            if matches and len(word) > len(longest):
                longest = word
        return longest
