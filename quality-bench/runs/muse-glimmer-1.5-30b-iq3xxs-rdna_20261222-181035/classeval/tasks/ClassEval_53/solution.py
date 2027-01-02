
import re, string
class LongestWord:
    def __init__(self): self.word_list=[]
    def add_word(self, word): self.word_list.append(word)
    def find_longest_word(self, sentence):
        if not self.word_list: return ''
        words=re.findall(r'\b\w+\b', sentence)
        candidates=[w for w in words if w in self.word_list]
        return max(candidates, key=len) if candidates else ''
