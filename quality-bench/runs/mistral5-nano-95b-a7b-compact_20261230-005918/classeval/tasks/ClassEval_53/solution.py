import re
import string


class LongestWord:
    """Find the longest sentence word known by the word list."""

    def __init__(self):
        self.word_list = []

    def add_word(self, word):
        self.word_list.append(word)

    def find_longest_word(self, sentence):
        if not self.word_list:
            return ""
        words = re.findall(r"[A-Za-z0-9]+", sentence)
        longest = ""
        for word in words:
            known = any(word == known_word or word in known_word for known_word in self.word_list)
            if known and len(word) > len(longest):
                longest = word
        return longest
