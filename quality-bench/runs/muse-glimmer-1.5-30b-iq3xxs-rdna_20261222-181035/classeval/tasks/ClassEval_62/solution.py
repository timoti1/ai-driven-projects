
class NLPDataProcessor:
    @staticmethod
    def construct_stop_word_list(): return ['a','an','the']
    @staticmethod
    def remove_stop_words(string_list, stop_word_list):
        return [[w for w in s.split() if w not in stop_word_list] for s in string_list]
    @staticmethod
    def process(string_list):
        return NLPDataProcessor.remove_stop_words(string_list, NLPDataProcessor.construct_stop_word_list())
