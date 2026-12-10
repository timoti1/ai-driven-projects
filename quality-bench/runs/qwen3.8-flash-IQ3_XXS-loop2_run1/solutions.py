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
        if ch == '(':
            depth += 1
            current += ch
        elif ch == ')':
            depth -= 1
            current += ch
            if depth == 0:
                result.append(current)
                current = ""
        # ignore spaces and other chars
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    lst = [w for w in lst if len(w) % 2 == 0]
    lst.sort(key=lambda w: (len(w), w))
    return lst


def sum_product(numbers: List[int]) -> tuple:
    s = 0
    p = 1
    for n in numbers:
        s += n
        p *= n
    return (s, p)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    mn = min(numbers)
    mx = max(numbers)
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
    def strength(ext):
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        return cap - sm
    best = max(extensions, key=lambda e: strength(e))
    return class_name + '.' + best


def sort_array(array):
    if not array:
        return []
    s = array[0] + array[-1]
    arr = sorted(array)
    if s % 2 == 1:
        return arr
    else:
        return arr[::-1]


def get_odd_collatz(n):
    result = []
    while n != 1:
        if n % 2 == 1:
            result.append(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    result.append(1)
    result.sort()
    return result


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels:
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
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
    for i, op in enumerate(operator):
        expr += op + str(operand[i + 1])
    return eval(expr)


def fib4(n: int):
    if n == 0:
        return 0
    if n == 1:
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
    if text == '':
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
    mag_sum = 0
    for x in arr:
        if x > 0:
            sign *= 1
        elif x < 0:
            sign *= -1
        else:
            sign = 0
        mag_sum += abs(x)
    return sign * mag_sum


def valid_date(date):
    if not date:
        return False
    parts = date.split('-')
    if len(parts) != 3:
        return False
    for p in parts:
        if not p.isdigit():
            return False
    mm, dd, yyyy = int(parts[0]), int(parts[1]), int(parts[2])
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
    if n == 0:
        return 0
    if n == 1:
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
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def check(s):
        d = 0
        for c in s:
            if c == '(':
                d += 1
            else:
                d -= 1
            if d < 0:
                return False
        return d == 0
    if check(lst[0] + lst[1]):
        return 'Yes'
    if check(lst[1] + lst[0]):
        return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    note_map = {'o': 4, 'o|': 2, '.|': 1}
    return [note_map[tok] for tok in music_string.split()]


def filter_integers(values: list) -> List[int]:
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    product = 0
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product = product * d if product != 0 else d
    return product
