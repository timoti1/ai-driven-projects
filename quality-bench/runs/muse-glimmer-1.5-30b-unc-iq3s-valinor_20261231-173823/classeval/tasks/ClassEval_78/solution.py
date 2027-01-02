import re
class SplitSentence:
    def split_sentences(self, sentences_string):
        return re.split(r'(?<=[.?])\s+', sentences_string)
    def count_words(self, sentence): return len([w for w in sentence.split() if w.isalpha()])
    def process_text_file(self, sentences_string):
        return max((self.count_words(s) for s in self.split_sentences(sentences_string)), default=0)
