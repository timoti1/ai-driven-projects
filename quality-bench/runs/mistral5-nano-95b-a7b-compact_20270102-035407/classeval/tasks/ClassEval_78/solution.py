import re


class SplitSentence:
    def split_sentences(self, sentences_string):
        return re.split(r'(?<!Mr\.)(?<=[.?])\s+', sentences_string)

    def count_words(self, sentence):
        count = 0
        for token in sentence.split():
            if re.search(r'[A-Za-z]', token) and not re.search(r'\d', token):
                count += 1
        return count

    def process_text_file(self, sentences_string):
        sentences = self.split_sentences(sentences_string)
        return max((self.count_words(sentence) for sentence in sentences), default=0)
