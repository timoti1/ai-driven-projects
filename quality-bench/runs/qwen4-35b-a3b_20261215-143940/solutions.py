from typing import List

def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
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
            if depth == 0:
                groups.append("".join(cur))
                cur = []
    return groups

def strlen(string: str) -> int:
    return len(string)

def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))

def sum_product(numbers: List[int]):
    s = 0
    p = 1
    for n in numbers:
        s += n
        p *= n
    return (s, p)

def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo, hi = min(numbers), max(numbers)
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
    m = sum(numbers) / len(numbers)
    return sum(abs(x - m) for x in numbers) / len(numbers)

def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]

def Strongest_Extension(class_name, extensions):
    def strength(ext):
        cap = sum(1 for ch in ext if ch.isupper())
        sm = sum(1 for ch in ext if ch.islower())
        return cap - sm
    best = max(extensions, key=strength)
    return f"{class_name}.{best}"

def sort_array(array):
    if not array:
        return []
    s = sorted(array)
    if (array[0] + array[-1]) % 2 == 0:
        return s[::-1]
    return s

def get_odd_collatz(n):
    seq = []
    cur = n
    while True:
        seq.append(cur)
        if cur == 1:
            break
        cur = cur // 2 if cur % 2 == 0 else 3 * cur + 1
    return sorted(x for x in seq if x % 2 == 1)

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels:
            left = word[i - 1]
            right = word[i + 1]
            if left not in vowels and right not in vowels:
                return word[i]
    return ""

def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
    return eval(expr)

def fib4(n: int):
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    for i in range(4, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3] + seq[-4])
        seq.pop(0)
    return seq[-1]

def string_to_md5(text):
    import hashlib
    if not text:
        return None
    return hashlib.md5(text.encode("utf-8")).hexdigest()

def below_zero(operations: List[int]) -> bool:
    bal = 0
    for op in operations:
        bal += op
        if bal < 0:
            return True
    return False

def prod_signs(arr):
    if not arr:
        return None
    prod = 1
    for x in arr:
        prod *= (1 if x > 0 else (-1 if x < 0 else 0))
    return prod * sum(abs(x) for x in arr)

def valid_date(date):
    parts = date.split("-")
    if len(parts) != 3:
        return False
    try:
        mm, dd, yyyy = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        return False
    if not (1 <= mm <= 12):
        return False
    max_day = {1: 31, 3: 31, 5: 31, 7: 31, 8: 31, 10: 31, 12: 31,
               4: 30, 6: 30, 9: 30, 11: 30, 2: 29}[mm]
    return 1 <= dd <= max_day and len(parts[2]) == 4

def fibfib(n: int):
    seq = [0, 0, 1]
    if n < 3:
        return seq[n]
    for i in range(3, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3])
        seq.pop(0)
    return seq[-1]

def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    a, b = lst
    for s in (a + b, b + a):
        bal = 0
        ok = True
        for ch in s:
            bal += 1 if ch == "(" else -1
            if bal < 0:
                ok = False
                break
        if ok and bal == 0:
            return "Yes"
    return "No"

def parse_music(music_string: str) -> List[int]:
    beats = {"o": 4, "o|": 2, ".|": 1}
    return [beats[n] for n in music_string.split()]

def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]

def digits(n):
    prod = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            prod *= d
            found = True
    return prod if found else 0