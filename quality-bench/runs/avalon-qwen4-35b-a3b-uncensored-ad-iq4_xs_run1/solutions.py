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
    for ch in paren_string:
        if ch == " ":
            continue
        current += ch
        if ch == "(":
            depth += 1
        else:
            depth -= 1
        if depth == 0:
            result.append(current)
            current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))


def sum_product(numbers: List[int]):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
    return (total, product)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
    return [(x - lo) / (hi - lo) for x in numbers]


def factorize(n: int) -> List[int]:
    result = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            result.append(d)
            n //= d
        d += 1
    if n > 1:
        result.append(n)
    return result


def next_smallest(lst):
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
    best = None
    best_strength = None
    for ext in extensions:
        cap = sum(1 for ch in ext if ch.isupper())
        sm = sum(1 for ch in ext if ch.islower())
        strength = cap - sm
        if best_strength is None or strength > best_strength:
            best_strength = strength
            best = ext
    return "{}.{}".format(class_name, best)


def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)


def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 == 1)


def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels:
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
                return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    ops = {"+": "+", "-": "-", "*": "*", "//": "//", "**": "**"}
    expr = str(operand[0])
    for op, x in zip(operator, operand[1:]):
        expr += ops[op] + str(x)
    return eval(expr)


def fib4(n: int):
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
        a, b, c, d = b, c, d, a + b + c + d
    return d


def string_to_md5(text):
    if not text:
        return None
    import hashlib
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
    product = 1
    for x in arr:
        if x > 0:
            product *= 1
        elif x < 0:
            product *= -1
        else:
            product = 0
    return product * sum(abs(x) for x in arr)


def valid_date(date):
    parts = date.split("-")
    if len(parts) != 3:
        return False
    mm, dd, yyyy = parts
    if len(mm) != 2 or len(dd) != 2 or len(yyyy) != 4:
        return False
    if not (mm.isdigit() and dd.isdigit() and yyyy.isdigit()):
        return False
    m = int(mm)
    d = int(dd)
    if not (1 <= m <= 12):
        return False
    if not (1 <= d <= 31):
        return False
    if m in (4, 6, 9, 11) and d > 30:
        return False
    if m == 2 and d > 29:
        return False
    return True


def fibfib(n: int):
    a, b, c = 0, 0, 1
    if n == 0:
        return a
    if n == 1:
        return b
    if n == 2:
        return c
    for _ in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def good(s):
        depth = 0
        for ch in s:
            depth += 1 if ch == "(" else -1
            if depth < 0:
                return False
        return depth == 0

    a, b = lst
    return "Yes" if good(a + b) or good(b + a) else "No"


def parse_music(music_string: str) -> List[int]:
    mapping = {"o": 4, "o|": 2, ".|": 1}
    return [mapping[tok] for tok in music_string.split()]


def filter_integers(values):
    return [v for v in values if type(v) == int]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0

class _Cyclic:
    def encode_cyclic(s: str):
        """
        returns encoded string by cycling groups of three characters.
        """
        # split string to groups. Each of length 3.
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        # cycle elements in each group. Unless group has fewer elements than 3.
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)
