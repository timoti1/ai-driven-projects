import re


class SplitSentence:
    """
    The class allows to split sentences, count words in a sentence, and process a text file to find the maximum word count.
    """

    ABBREVIATIONS = [
        'Mr', 'Mrs', 'Ms', 'Dr', 'Prof', 'Sr', 'Jr', 'St', 'vs', 'etc', 'e.g', 'i.e',
        'Fig', 'No', 'Inc', 'Ltd', 'Co',
    ]

    def split_sentences(self, sentences_string):
        """
        Split a string into a list of sentences. Sentences end with . or ? and with a space after that. Please note that Mr. also end with . but are not sentences.
        :param sentences_string: string, string to split
        :return: list, split sentence list
        >>> ss = SplitSentence()
        >>> ss.split_sentences("aaa aaaa. bb bbbb bbb? cccc cccc. dd ddd?")
        ['aaa aaaa.', 'bb bbbb bbb?', 'cccc cccc.', 'dd ddd?']
        """
        if sentences_string is None:
            return []
        text = sentences_string.strip()
        if not text:
            return []

        # protect common abbreviations such as "Mr." from being treated as a
        # sentence end
        protected = text
        for abbreviation in self.ABBREVIATIONS:
            protected = re.sub(
                r'(?<!\w)' + abbreviation + r'\.\s',
                abbreviation + '\x00 ',
                protected,
            )

        parts = re.split(r'(?<=[.?])\s+', protected)
        sentences = []
        for part in parts:
            part = part.replace('\x00 ', '. ').replace('\x00', '.')
            part = part.strip()
            if part:
                sentences.append(part)
        return sentences

    def count_words(self, sentence):
        """
        Count the number of words in a sentence. Note that words are separated by spaces and that punctuation marks and numbers are not counted as words.
        :param sentence: string, sentence to be counted, where words are separated by spaces
        :return: int, number of words in the sentence
        >>> ss = SplitSentence()
        >>> ss.count_words("abc def")
        2
        """
        if not sentence:
            return 0
        words = 0
        for token in str(sentence).split():
            cleaned = re.sub(r'[^0-9A-Za-z]', '', token)
            if cleaned and re.search(r'[A-Za-z]', cleaned):
                words += 1
        return words

    def process_text_file(self, sentences_string):
        """
        Given a text, return the number of words in the longest sentence
        :param sentences_string: string, undivided long sentence
        :return: int, the number of words in the longest sentence
        >>> ss = SplitSentence()
        >>> ss.process_text_file("aaa aaaa. bb bbbb bbb? cccc ccccccc cc ccc. dd ddd?")
        4
        """
        sentences = self.split_sentences(sentences_string)
        if not sentences:
            return 0
        return max(self.count_words(sentence) for sentence in sentences)
