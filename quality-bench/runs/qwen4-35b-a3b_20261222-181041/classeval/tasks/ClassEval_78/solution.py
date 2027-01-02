import re


class SplitSentence:
    """
    The class allows to split sentences, count words in a sentence, and process a text file to find the maximum word count.
    """

    def split_sentences(self, sentences_string):
        """
        Split a string into a list of sentences. Sentences end with . or ?
        followed by a space. Abbreviations like "Mr." do not end sentences.
        """
        pattern = (r'(?<!Mr)(?<!Mrs)(?<!Ms)(?<!Dr)(?<!mr)(?<!mrs)(?<!ms)'
                   r'(?<!dr)(?<=[.?!])\s+')
        parts = re.split(pattern, sentences_string)
        return [part.strip() for part in parts if part.strip()]

    def count_words(self, sentence):
        """
        Count the number of words in a sentence. Punctuation marks and
        numbers are not counted as words.
        """
        return len(re.findall(r'[A-Za-z]+', sentence))

    def process_text_file(self, sentences_string):
        """
        Return the number of words in the longest sentence.
        """
        sentences = self.split_sentences(sentences_string)
        if not sentences:
            return 0
        return max(self.count_words(sentence) for sentence in sentences)