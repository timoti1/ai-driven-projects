from typing import List

def reverse_delete(s, c):
    result = "".join(ch for ch in s if ch not in c)
    return (result, result == result[::-1])

def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    depth = 0
    start = 0
    for i, ch in enumerate(paren_string):
        if ch == ' ':
            continue
        if ch == '(':
            if depth == 0:
                start = i
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                groups.append(paren_string[start:i + 1].replace(' ', ''))
    return groups

def strlen(string: str) -> int:
    return len(string)

def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))

def sum_product(numbers):
    total = 0
    prod = 1
    for n in numbers:
        total += n
        prod *= n
    return (total, prod)

def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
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
        cap = sum(1 for ch in ext if ord('A') <= ord(ch) <= ord('Z'))
        sm = sum(1 for ch in ext if ord('a') <= ord(ch) <= ord('z'))
        strength = cap - sm
        if best_strength is None or strength > best_strength:
            best_strength = strength
            best = ext
    return class_name + "." + best

def sort_array(array):
    if not array:
        return []
    new_arr = list(array)
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(new_arr)
    return sorted(new_arr, reverse=True)

def get_odd_collatz(n):
    odds = set()
    while True:
        if n % 2 == 1:
            odds.add(n)
        if n == 1:
            break
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(odds)

def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and i + 1 < len(word) and word[i + 1] not in vowels:
            return word[i]
    return ""

def decode_cyclic(s: str):
    def encode_cyclic(s: str):
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)

    result = []
    for i in range(0, len(s), 3):
        group = s[i:i + 3]
        if len(group) == 3:
            result.append(group[2] + group[0] + group[1])
        else:
            result.append(group)
    return "".join(result)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += " " + op + " " + str(val)
    return eval(expr)

def fib4(n: int):
    if n < 0:
        return None
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    for i in range(4, n + 1):
        seq.append(seq[i - 1] + seq[i - 2] + seq[i - 3] + seq[i - 4])
    return seq[n]

def string_to_md5(text):
    import hashlib
    if text == "":
        return None
    return hashlib.md5(text.encode('utf-8')).hexdigest()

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
        sign *= (x > 0) - (x < 0)
    return sum(abs(x) for x in arr) * sign

def valid_date(date):
    import re
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", date)
    if not m:
        return False
    month = int(m.group(1))
    day = int(m.group(2))
    year = int(m.group(3))
    if not (1 <= month <= 12):
        return False
    if month in (4, 6, 9, 11):
        max_day = 30
    elif month == 2:
        max_day = 29
    else:
        max_day = 31
    if not (1 <= day <= max_day):
        return False
    return True

def fibfib(n: int):
    if n <= 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 1
    a, b, c = 0, 0, 1
    for i in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c

def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n % 2 == 0 and n >= 8

def match_parens(lst):
    s1, s2 = lst
    for s in (s1 + s2, s2 + s1):
        balance = 0
        ok = True
        for ch in s:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
                if balance < 0:
                    ok = False
                    break
        if ok and balance == 0:
            return "Yes"
    return "No"

def parse_music(music_string: str) -> List[int]:
    notes = music_string.split()
    beats = []
    for token in notes:
        if token == "o":
            beats.append(4)
        elif token == "o|":
            beats.append(2)
        elif token == ".|":
            beats.append(1)
    return beats

def filter_integers(values):
    return [x for x in values if isinstance(x, int) and not isinstance(x, bool)]

def digits(n):
    result = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            found = True
            result *= d
    if not found:
        return 0
    return result
