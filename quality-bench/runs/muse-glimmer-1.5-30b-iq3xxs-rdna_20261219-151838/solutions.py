from typing import List

def reverse_delete(s, c):
    result = "".join(ch for ch in s if ch not in c)
    return (result, result == result[::-1])

def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    depth = 0
    current = ""
    for ch in paren_string:
        if ch == " ":
            continue
        current += ch
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if depth == 0 and current:
            groups.append(current)
            current = ""
    return groups

def strlen(string: str) -> int:
    return len(string)

def sorted_list_sum(lst):
    filtered = [w for w in lst if len(w) % 2 == 0]
    return sorted(filtered, key=lambda w: (len(w), w))

def sum_product(numbers: List[int]):
    total = 0
    prod = 1
    for x in numbers:
        total += x
        prod *= x
    return (total, prod)

def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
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
    if len(uniq) < 2:
        return None
    return uniq[1]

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
    return f"{class_name}.{best}"

def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    else:
        return sorted(array, reverse=True)

def get_odd_collatz(n):
    seq = []
    x = n
    while True:
        seq.append(x)
        if x == 1:
            break
        if x % 2 == 0:
            x //= 2
        else:
            x = 3 * x + 1
    return sorted([v for v in seq if v % 2 == 1])

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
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
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += f" {op} {val}"
    return eval(expr)

def fib4(n: int):
    if n < 4:
        return [0, 0, 2, 0][n]
    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
        nxt = a + b + c + d
        a, b, c, d = b, c, d, nxt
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
    total = sum(abs(x) for x in arr)
    prod = 1
    for x in arr:
        if x > 0:
            prod *= 1
        elif x < 0:
            prod *= -1
        else:
            prod *= 0
    return total * prod

def valid_date(date):
    import re
    if not date:
        return False
    if not re.fullmatch(r"\d+-\d+-\d+", date):
        return False
    parts = date.split("-")
    try:
        mm = int(parts[0])
        dd = int(parts[1])
        yy = int(parts[2])
    except Exception:
        return False
    if mm < 1 or mm > 12:
        return False
    if mm in (1, 3, 5, 7, 8, 10, 12):
        if dd < 1 or dd > 31:
            return False
    elif mm in (4, 6, 9, 11):
        if dd < 1 or dd > 30:
            return False
    elif mm == 2:
        if dd < 1 or dd > 29:
            return False
    return True

def fibfib(n: int):
    if n < 3:
        return [0, 0, 1][n]
    a, b, c = 0, 0, 1
    for _ in range(3, n + 1):
        nxt = a + b + c
        a, b, c = b, c, nxt
    return c

def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            if ch == "(":
                bal += 1
            else:
                bal -= 1
            if bal < 0:
                return False
        return bal == 0
    return "Yes" if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else "No"

def parse_music(music_string: str) -> List[int]:
    result = []
    for token in music_string.split():
        if token == "o":
            result.append(4)
        elif token == "o|":
            result.append(2)
        elif token == ".|":
            result.append(1)
    return result

def filter_integers(values: List[int]) -> List[int]:
    return [v for v in values if type(v) == int]

def digits(n):
    prod = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            prod *= d
            found = True
    return prod if found else 0
