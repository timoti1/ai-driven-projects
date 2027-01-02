STATUS_WIN = 'win'
STATUS_LOSE = 'lose'
STATUS_ONGOING = 'ongoing'


class Hangman:
    def __init__(self, word):
        self.word = word
        self.remaining_guesses = 9
        self.status = STATUS_ONGOING
        self.guessed = set()

    def guess(self, char):
        if self.status != STATUS_ONGOING:
            raise ValueError("The game has already ended.")
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError("Guess must be a single character.")
        self.guessed.add(char)
        if char in self.word:
            if all(letter in self.guessed for letter in self.word):
                self.status = STATUS_WIN
        else:
            self.remaining_guesses -= 1
            if self.remaining_guesses == 0:
                self.status = STATUS_LOSE

    def get_masked_word(self):
        return "".join(letter if letter in self.guessed else "_" for letter in self.word)

    def get_status(self):
        return self.status
