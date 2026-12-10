from typing import List


def reverse_delete(s, c):
    s = "".join(ch for ch in s if ch not in c)
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    depth = 0
    cur = []
    for ch in paren_string:
        if ch == " ":
            continue
        cur.append(ch)
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and cur:
                groups.append("".join(cur))
                cur = []
    return groups


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))


def sum_product(numbers: List[int]):
    total = 0
    prod = 1
    for n in numbers:
        total += n
        prod *= n
    return (total, prod)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo, hi = min(numbers), max(numbers)
    if hi == lo:
        return [0.0] * len(numbers)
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
    uniq = sorted(set(lst))
    return uniq[1] if len(uniq) >= 2 else None


def sum_to_n(n: int):
    return n * (n + 1) // 2

def mean_absolute_deviation(numbers: List[float]) -> float:
    if not numbers:
        return 0.0
    m = sum(numbers) / len(numbers)
    return sum(abs(x - m) for x in numbers) / len(numbers)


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
            best, best_strength = ext, strength
    return f"{class_name}.{best}"


def sort_array(array):
    arr = list(array)
    if not arr:
        return arr
    if (arr[0] + arr[-1]) % 2 == 1:
        return sorted(arr)
    return sorted(arr, reverse=True)


def get_odd_collatz(n):
    odds = []
    while True:
        if n % 2 == 1:
            odds.append(n)
        if n == 1:
            break
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(odds)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels:
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
                return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):(3 * i + 3)] for i in range((len(s) + 2) // 3)]
    decoded = []
    for g in groups:
        if len(g) == 3:
            decoded.append(g[-1] + g[:2])
        else:
            decoded.append(g)
    return "".join(decoded)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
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
    return hashlib.md5(text.encode("utf-8")).hexdigest()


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
    total = 0
    for x in arr:
        total += abs(x)
        sign *= (1 if x > 0 else (-1 if x < 0 else 0))
    return total * sign


def valid_date(date):
    import re
    if not date:
        return False
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", date)
    if not m:
        return False
    mm, dd, yyyy = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1 <= mm <= 12):
        return False
    if mm in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif mm in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    return 1 <= dd <= max_day


def fibfib(n: int):
    a, b, c = 0, 0, 1
    if n == 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 1
    for _ in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return isinstance(n, int) and n >= 8 and n % 2 == 0


def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            bal += 1 if ch == "(" else -1
            if bal < 0:
                return False
        return bal == 0
    a, b = lst[0], lst[1]
    return "Yes" if good(a + b) or good(b + a) else "No"


def parse_music(music_string: str) -> List[int]:
    beats = {"o": 4, "o|": 2, ".|": 1}
    return [beats[tok] for tok in music_string.split() if tok]


def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0


def encode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
