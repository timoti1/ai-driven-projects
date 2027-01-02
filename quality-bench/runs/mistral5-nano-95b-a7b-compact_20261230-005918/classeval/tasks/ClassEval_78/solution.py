import re
import string


class SplitSentence:
    """Sentence splitting and word-count utilities."""

    def split_sentences(self, sentences_string):
        sentences = []
        start = 0
        for match in re.finditer(r"[.!?](?:\s+|$)", sentences_string):
            prefix = sentences_string[:match.start()]
            if re.search(r"\bMr\.$", prefix):
                continue
            end = match.end()
            sentence = sentences_string[start:end].strip()
            if sentence:
                sentences.append(sentence.rstrip())
            start = end
        remainder = sentences_string[start:].strip()
        if remainder:
            sentences.append(remainder)
        return sentences

    def count_words(self, sentence):
        count = 0
        for token in sentence.split():
            cleaned = token.strip(string.punctuation)
            if cleaned.isalpha():
                count += 1
        return count

    def process_text_file(self, sentences_string):
        sentences = self.split_sentences(sentences_string)
        return max((self.count_words(sentence) for sentence in sentences), default=0)
