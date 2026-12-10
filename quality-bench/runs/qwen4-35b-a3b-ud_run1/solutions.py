from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [string for string in strings if string.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = []
    depth = 0
    for ch in paren_string:
        if ch == ' ':
            continue
        current.append(ch)
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                result.append(''.join(current))
                current = []
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    filtered = [word for word in lst if len(word) % 2 == 0]
    return sorted(filtered, key=lambda w: (len(w), w))


def sum_product(numbers):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
    return (total, product)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    min_val = min(numbers)
    max_val = max(numbers)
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
    def strength(ext):
        return sum(1 for ch in ext if ch.isupper()) - sum(1 for ch in ext if ch.islower())

    best = max(extensions, key=strength)
    return f"{class_name}.{best}"


def sort_array(array):
    arr = list(array)
    if len(arr) == 0:
        return []
    if (arr[0] + arr[-1]) % 2 == 1:
        return sorted(arr)
    return sorted(arr, reverse=True)


def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 == 1)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    def encode_cyclic(s: str):
        # helper as given in the prompt, kept here for reference/completeness
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)

    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, num in zip(operator, operand[1:]):
        expr += op + str(num)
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
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def below_zero(operations):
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
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    parts = date.split('-')
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return False
    month, day, year = int(parts[0]), int(parts[1]), int(parts[2])
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    max_days = {1: 31, 2: 29, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
    return day <= max_days[month]


def fibfib(n: int):
    seq = [0, 0, 1]
    if n < 3:
        return seq[n]
    a, b, c = 0, 0, 1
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
            depth += 1 if ch == '(' else -1
            if depth < 0:
                return False
        return depth == 0

    a, b = lst[0], lst[1]
    return 'Yes' if (good(a + b) or good(b + a)) else 'No'


def parse_music(music_string: str) -> List[int]:
    mapping = {'o': 4, 'o|': 2, '.|': 1}
    return [mapping[t] for t in music_string.split(' ') if t in mapping]


def filter_integers(values):
    return [v for v in values if type(v) is int]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0
