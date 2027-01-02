class Manacher:
    def __init__(self, input_string) -> None:
        self.input_string = input_string

    def palindromic_length(self, center, diff, string):
        if center - diff < 0 or center + diff >= len(string):
            return 0
        if string[center - diff] == string[center + diff]:
            return 1 + self.palindromic_length(center, diff + 1, string)
        return 0

    def palindromic_string(self):
        text = self.input_string
        if not text:
            return ''
        best_start, best_length = 0, 1
        for center in range(len(text)):
            for left, right in ((center, center), (center, center + 1)):
                while left >= 0 and right < len(text) and text[left] == text[right]:
                    length = right - left + 1
                    if length > best_length:
                        best_start, best_length = left, length
                    left -= 1
                    right += 1
        return text[best_start:best_start + best_length]
