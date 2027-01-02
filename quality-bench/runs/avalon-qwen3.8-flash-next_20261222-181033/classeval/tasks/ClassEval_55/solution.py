class Manacher:
    """
    This is a class that implements a manacher algorithm to find the Longest palindromic substring in a given string.
    """

    def __init__(self, input_string) -> None:
        """
        Initializes the Manacher class with the given input_string.
        :param input_string: The input_string to be searched, str.
        """
        self.input_string = input_string

    def palindromic_length(self, center, diff, string):
        """
        Recursively calculates the length of the palindromic substring based on a given center, difference value, and input string.
        :param center: The center of the palindromic substring, int.
        :param diff: The difference between the center and the current position, int.
        :param string: The string to be searched, str.
        :return: The length of the palindromic substring, int.
        >>> manacher = Manacher('ababa')
        >>> manacher.palindromic_length(2, 1, 'a|b|a|b|a')
        2

        """
        if center - diff < 0 or center + diff + 1 >= len(string):
            return 0
        palindromic_length = 0
        for i in range(1, diff + 1):
            if string[center - i] != string[center + i]:
                return palindromic_length
            palindromic_length += 2
        return palindromic_length

    def palindromic_string(self):
        """
        Finds the longest palindromic substring in the given string.
        :return: The longest palindromic substring, str.
        >>> manacher = Manacher('ababaxse')
        >>> manacher.palindromic_string()
        'ababa'

        """
        text = self.input_string
        if text is None or text == '':
            return ''

        # insert a separator between every character (and at both ends)
        processed = '|' + '|'.join(text) + '|'
        length = len(processed)
        radii = [0] * length
        center = right = 0
        best_center = 0
        best_radius = 0

        for i in range(1, length - 1):
            mirror = 2 * center - i
            if i < right:
                radii[i] = min(right - i, radii[mirror])
            # try to expand around i
            while (i - radii[i] - 1 >= 0
                   and i + radii[i] + 1 < length
                   and processed[i - radii[i] - 1] == processed[i + radii[i] + 1]):
                radii[i] += 1
            if i + radii[i] > right:
                center, right = i, i + radii[i]
            if radii[i] > best_radius:
                best_radius = radii[i]
                best_center = i

        start = (best_center - best_radius) // 2
        return text[start:start + best_radius]
