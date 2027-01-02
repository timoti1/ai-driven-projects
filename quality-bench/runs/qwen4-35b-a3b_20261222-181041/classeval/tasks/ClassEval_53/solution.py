import re
import string


class LongestWord:
    """
    This is a class allows to add words to a list and find the longest word in a given sentence by comparing the words with the ones in the word list.
    """

    def __init__(self):
        """
        Initialize a list of word.
        """
        self.word_list = []

    def add_word(self, word):
        """
        Append the input word into self.word_list.
        """
        self.word_list.append(word)

    def find_longest_word(self, sentence):
        """
        Remove punctuation marks and split a sentence into words. Find the
        longest split word that is in self.word_list (case sensitive).
        """
        if not self.word_list:
            return ''
        table = str.maketrans('', '', string.punctuation)
        words = sentence.translate(table).split()
        candidates = [w for w in words if w in self.word_list]
        if not candidates:
            return ''
        return max(candidates, key=len)