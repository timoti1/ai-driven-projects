class NLPDataProcessor:
    """Tokenize strings and remove a predefined set of stop words."""

    @staticmethod
    def construct_stop_word_list():
        return ["a", "an", "the"]

    @staticmethod
    def remove_stop_words(string_list, stop_word_list):
        stop_words = set(stop_word_list)
        return [
            [word for word in string.split() if word not in stop_words]
            for string in string_list
        ]

    @staticmethod
    def process(string_list):
        return NLPDataProcessor.remove_stop_words(
            string_list, NLPDataProcessor.construct_stop_word_list()
        )
