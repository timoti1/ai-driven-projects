from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = ""
    depth = 0
    for char in paren_string:
        if char == ' ':
            continue
        current += char
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
        if depth == 0:
            result.append(current)
            current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    result = [s for s in lst if len(s) % 2 == 0]
    return sorted(result, key=lambda x: (len(x), x))


def sum_product(numbers: List[int]):
    if not numbers:
        return (0, 1)
    s = sum(numbers)
    p = 1
    for n in numbers:
        p *= n
    return (s, p)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    min_val = min(numbers)
    max_val = max(numbers)
    if max_val == min_val:
        return [0.0 for _ in numbers]
    return [(x - min_val) / (max_val - min_val) for x in numbers]


def factorize(n: int) -> List[int]:
    factors = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    if n > 1:
        factors.append(n)
    return factors


def next_smallest(lst):
    if len(lst) < 2:
        return None
    unique = sorted(set(lst))
    if len(unique) < 2:
        return None
    return unique[1]


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    mean = sum(numbers) / len(numbers)
    mad = sum(abs(x - mean) for x in numbers) / len(numbers)
    return mad


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(ext):
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        return cap - sm

    strongest = max(extensions, key=strength)
    return class_name + "." + strongest


def sort_array(array):
    if len(array) <= 1:
        return list(array)
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    else:
        return sorted(array, reverse=True)


def get_odd_collatz(n):
    odds = []
    while n != 1:
        if n % 2 == 1:
            odds.append(n)
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
    odds.append(1)
    return sorted(odds)


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def encode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for i, op in enumerate(operator):
        expression += " " + op + " " + str(operand[i + 1])
    return eval(expression)


def fib4(n: int):
    if n == 0 or n == 1:
        return 0
    if n == 2:
        return 2
    if n == 3:
        return 0
    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
        a, b, c, d = b, c, d, a + b + c + d
    return d


def string_to_md5(text):
    import hashlib
    if not text:
        return None
    return hashlib.md5(text.encode()).hexdigest()


def below_zero(operations: List[int]) -> bool:
    balance = 0
    for op in operations:
        balance += op
        if balance < 0:
            return True
    return False


def prod_signs(arr):
    if not arr:
        return None
    sign_product = 1
    magnitude_sum = 0
    for x in arr:
        if x > 0:
            sign_product *= 1
        elif x < 0:
            sign_product *= -1
        else:
            sign_product *= 0
        magnitude_sum += abs(x)
    return magnitude_sum * sign_product


def valid_date(date):
    import re
    if not date:
        return False
    # Format: mm-dd-yyyy
    if not re.match(r'^\d{2}-\d{2}-\d{4}$', date):
        return False
    parts = date.split('-')
    month = int(parts[0])
    day = int(parts[1])
    year = int(parts[2])
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        if day > 31:
            return False
    elif month in (4, 6, 9, 11):
        if day > 30:
            return False
    elif month == 2:
        if day > 29:
            return False
    return True


def fibfib(n: int):
    if n == 0 or n == 1:
        return 0
    if n == 2:
        return 1
    a, b, c = 0, 0, 1
    for _ in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    # Sum of exactly 4 positive even numbers: minimum is 2+2+2+2 = 8
    # Must be even (sum of 4 even numbers is even)
    if n < 8 or n % 2 != 0:
        return False
    return True


def match_parens(lst):
    # Try both orderings
    def is_good(s):
        balance = 0
        for ch in s:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                return False
        return balance == 0

    if is_good(lst[0] + lst[1]) or is_good(lst[1] + lst[0]):
        return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    mapping = {'o': 4, 'o|': 2, '.|': 1}
    result = []
    i = 0
    tokens = music_string.split()
    for token in tokens:
        result.append(mapping[token])
    return result


def filter_integers(values: List) -> List[int]:
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    product = 1
    found_odd = False
    for d in str(n):
        digit = int(d)
        if digit % 2 == 1:
            product *= digit
            found_odd = True
    if not found_odd:
        return 0
    return product
