
import re
class SplitSentence:
    def split_sentences(self, sentences_string):
        return [s for s in re.split(r'(?<=[.?!])\\s+', sentences_string) if s]
    def count_words(self, sentence):
        return sum(1 for w in sentence.split() if re.search(r'[A-Za-z]', w))
    def process_text_file(self, sentences_string):
        return max((self.count_words(s) for s in self.split_sentences(sentences_string)), default=0)
