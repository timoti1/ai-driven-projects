class Manacher:
    """
    This is a class that implements a manacher algorithm to find the Longest palindromic substring in a given string.
    """

    def __init__(self, input_string) -> None:
        """
        Initializes the Manacher class with the given input_string.
        """
        self.input_string = input_string

    def palindromic_length(self, center, diff, string):
        """
        Recursively calculates the length of the palindromic substring based on
        a given center, difference value, and input string.
        """
        if center - diff < 0 or center + diff >= len(string):
            return diff - 1
        if string[center - diff] == string[center + diff]:
            return self.palindromic_length(center, diff + 1, string)
        return 2 * diff - 1

    def palindromic_string(self):
        """
        Finds the longest palindromic substring in the given string.
        """
        s = self.input_string
        n = len(s)
        best = ''
        for i in range(n):
            for j in range(i, n):
                sub = s[i:j + 1]
                if sub == sub[::-1] and len(sub) > len(best):
                    best = sub
        return best