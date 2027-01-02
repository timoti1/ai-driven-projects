class Manacher:
    """Find the longest palindromic substring using Manacher's radii."""

    def __init__(self, input_string):
        self.input_string = input_string

    def palindromic_length(self, center, diff, string):
        # Expand from the supplied center and difference, returning the radius.
        radius = max(0, diff)
        while center - radius - 1 >= 0 and center + radius < len(string):
            if string[center - radius - 1] != string[center + radius]:
                break
            radius += 1
        return radius

    def palindromic_string(self):
        text = self.input_string
        if not text:
            return ""
        # Manacher radii for odd and even length palindromes.
        n = len(text)
        d1 = [0] * n
        left = right = 0
        for i in range(n):
            k = 1 if i > right else min(d1[left + right - i], right - i + 1)
            while i - k >= 0 and i + k < n and text[i - k] == text[i + k]:
                k += 1
            d1[i] = k
            if i + k - 1 > right:
                left, right = i - k + 1, i + k - 1
        d2 = [0] * n
        left = right = -1
        for i in range(n):
            k = 0 if i > right else min(d2[left + right - i + 1], right - i + 1)
            while i + k < n and i - k - 1 >= 0 and text[i + k] == text[i - k - 1]:
                k += 1
            d2[i] = k
            if i + k - 1 > right:
                left, right = i - k, i + k - 1
        best_length = 0
        best_start = 0
        for i, radius in enumerate(d1):
            if 2 * radius - 1 > best_length:
                best_length = 2 * radius - 1
                best_start = i - radius + 1
        for i, radius in enumerate(d2):
            if 2 * radius > best_length:
                best_length = 2 * radius
                best_start = i - radius
        return text[best_start:best_start + best_length]
