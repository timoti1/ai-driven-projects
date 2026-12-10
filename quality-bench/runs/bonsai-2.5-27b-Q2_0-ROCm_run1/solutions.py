from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = []
    depth = 0
    for ch in paren_string:
        if ch == "(":
            depth += 1
            current.append(ch)
        elif ch == ")":
            depth -= 1
            current.append(ch)
            if depth == 0:
                result.append("".join(current))
                current = []
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([s for s in lst if len(s) % 2 == 0], key=lambda s: (len(s), s))


def sum_product(numbers: List[int]):
    import math
    return (sum(numbers), math.prod(numbers))


def rescale_to_unit(numbers: List[float]) -> List[float]:
    mn, mx = min(numbers), max(numbers)
    if mx == mn:
        return [0.0] * len(numbers)
    return [(x - mn) / (mx - mn) for x in numbers]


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
    unique = sorted(set(lst))
    if len(unique) < 2:
        return None
    return unique[1]


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(x):
        cap = sum(1 for ch in x if ch.isupper())
        sm = sum(1 for ch in x if ch.islower())
        return cap - sm
    best = extensions[0]
    for e in extensions[1:]:
        if strength(e) > strength(best):
            best = e
    return class_name + "." + best


def sort_array(array):
    if not array:
        return []
    copy = list(array)
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(copy)
    else:
        return sorted(copy, reverse=True)


def get_odd_collatz(n):
    seq = []
    while n > 0:
        if n % 2 == 1:
            seq.append(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(set(seq))


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, num in zip(operator, operand[1:]):
        expr += " " + op + " " + str(num)
    return eval(expr)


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
    sign = 1
    for x in arr:
        if x > 0:
            sign *= 1
        elif x < 0:
            sign *= -1
        else:
            sign = 0
    return sum(abs(x) for x in arr) * sign


def valid_date(date):
    parts = date.split("-")
    if len(parts) != 3:
        return False
    try:
        mm, dd = int(parts[0]), int(parts[1])
        int(parts[2])
    except ValueError:
        return False
    if not (1 <= mm <= 12):
        return False
    if mm == 2:
        maxd = 29
    elif mm in (4, 6, 9, 11):
        maxd = 30
    else:
        maxd = 31
    return 1 <= dd <= maxd


def fibfib(n: int):
    if n in (0, 1):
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
    return n % 2 == 0 and n >= 8


def match_parens(lst):
    def is_good(s):
        bal = 0
        for ch in s:
            bal += 1 if ch == "(" else -1
            if bal < 0:
                return False
        return bal == 0
    return 'Yes' if is_good(lst[0] + lst[1]) or is_good(lst[1] + lst[0]) else 'No'


def parse_music(music_string: str) -> List[int]:
    beats = {'o': 4, 'o|': 2, '.|': 1}
    return [beats[n] for n in music_string.split()]


def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    prod = 1
    found = False
    while n:
        d = n % 10
        if d % 2 == 1:
            prod *= d
            found = True
        n //= 10
    return prod if found else 0


def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # cycle elements in each group. Unless group has fewer elements than 3.
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
