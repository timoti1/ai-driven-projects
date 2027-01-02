STATUS_WIN='win'; STATUS_LOSE='lose'; STATUS_ONGOING='ongoing'
class Hangman:
    def __init__(self,word):
        self.word=word.lower(); self.remaining_guesses=9; self.status=STATUS_ONGOING; self.guessed=set()
    def guess(self,char):
        if self.status!=STATUS_ONGOING: raise ValueError("The game has already ended.")
        c=char.lower()
        if c in self.guessed: return
        self.guessed.add(c)
        if c not in self.word:
            self.remaining_guesses-=1
            if self.remaining_guesses<=0: self.status=STATUS_LOSE
        else:
            if all(ch in self.guessed for ch in self.word): self.status=STATUS_WIN
    def get_masked_word(self):
        return "".join(ch if ch in self.guessed else "*" for ch in self.word)
    def get_status(self): return self.status
