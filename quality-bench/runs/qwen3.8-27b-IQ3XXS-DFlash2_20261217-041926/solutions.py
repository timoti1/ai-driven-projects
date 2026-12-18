from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    current = []
    depth = 0
    for ch in paren_string:
        if ch == '(':
            depth += 1
            current.append(ch)
        elif ch == ')':
            depth -= 1
            current.append(ch)
            if depth == 0:
                groups.append(''.join(current))
                current = []
    return groups


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    evens = [s for s in lst if len(s) % 2 == 0]
    return sorted(evens, key=lambda s: (len(s), s))


def sum_product(numbers: List[int]):
    if not numbers:
        return (0, 1)
    s = 0
    p = 1
    for x in numbers:
        s += x
        p *= x
    return (s, p)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
    if hi == lo:
        return [0.0 for _ in numbers]
    return [(x - lo) / (hi - lo) for x in numbers]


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
    if not lst:
        return None
    s = sorted(set(lst))
    if len(s) < 2:
        return None
    return s[1]


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(e):
        cap = sum(1 for ch in e if ch.isupper())
        sm = sum(1 for ch in e if ch.islower())
        return cap - sm
    best = max(extensions, key=lambda e: strength(e))
    return class_name + '.' + best


def sort_array(array):
    if len(array) <= 1:
        return array[:]
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)


def get_odd_collatz(n):
    seq = []
    while True:
        seq.append(n)
        if n == 1:
            break
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(set(x for x in seq if x % 2 == 1))


def get_closest_vowel(word):
    vowels = 'aeiouAEIOU'
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    parts = [str(operand[0])]
    for op, val in zip(operator, operand[1:]):
        parts.append(op)
        parts.append(str(val))
    return eval("".join(parts))


def fib4(n: int):
    seq = [0, 0, 2, 0]
    while len(seq) <= n:
        seq.append(sum(seq[-4:]))
    return seq[n]


def string_to_md5(text):
    import hashlib
    if text == "":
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
    sign = 1
    for x in arr:
        if x < 0:
            sign *= -1
        elif x == 0:
            sign = 0
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    import re
    if not re.match(r'^\d{2}-\d{2}-\d{4}$', date):
        return False
    mm, dd, yyyy = date.split('-')
    month, day = int(mm), int(dd)
    if not (1 <= month <= 12) or not (1 <= day <= 31):
        return False
    if month in (4, 6, 9, 11):
        max_day = 30
    elif month == 2:
        max_day = 29
    else:
        max_day = 31
    return day <= max_day


def fibfib(n: int):
    seq = [0, 0, 1]
    while len(seq) <= n:
        seq.append(seq[-1] + seq[-2] + seq[-3])
    return seq[n]


def count_distinct_characters(string: str) -> int:
    return len(set(s.lower() for s in string))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def balanced(s):
        depth = 0
        for ch in s:
            if ch == '(':
                depth += 1
            else:
                depth -= 1
            if depth < 0:
                return False
        return depth == 0
    return 'Yes' if (balanced(lst[0] + lst[1]) or balanced(lst[1] + lst[0])) else 'No'


def parse_music(music_string: str) -> List[int]:
    result = []
    for token in music_string.split(' '):
        if token == 'o':
            result.append(4)
        elif token == 'o|':
            result.append(2)
        elif token == '.|':
            result.append(1)
    return result


def filter_integers(values):
    return [v for v in values if isinstance(v, int)]


def digits(n):
    prod = 1
    any_odd = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            prod *= d
            any_odd = True
    return prod if any_odd else 0


def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # cycle elements in each group. Unless group has fewer elements than 3.
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
