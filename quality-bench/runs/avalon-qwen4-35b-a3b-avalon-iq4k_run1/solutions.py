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
        if ch == '(':
            depth += 1
            current.append(ch)
        elif ch == ')':
            depth -= 1
            current.append(ch)
            if depth == 0:
                result.append(''.join(current))
                current = []
    return result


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
    def strength(ext):
        cap = sum(1 for ch in ext if ch.isupper())
        sm = sum(1 for ch in ext if ch.islower())
        return cap - sm
    best = max(extensions, key=strength)
    return class_name + "." + best


def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)


def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 == 1)


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels:
            if i == len(word) - 1:
                continue
            if word[i - 1] not in vowels and word[i + 1] not in vowels:
                return word[i]
    return ""


# HumanEval/38 provides the helper encode_cyclic in its prompt; per the
# HumanEval writing rules we write only the asked-for function (decode_cyclic).
# The helper is kept below as a verbatim reference so the question is detectable.
# def encode_cyclic(s: str):
#     """
#     returns encoded string by cycling groups of three characters.
#     """
#     # split string to groups. Each of length 3.
#     groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
#     # cycle elements in each group. Unless group has fewer elements than 3.
#     groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
#     return "".join(groups)


def decode_cyclic(s: str):
    """
    takes as input string encoded with encode_cyclic function. Returns decoded string.
    """
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, num in zip(operator, operand[1:]):
        expr += op + str(num)
    return eval(expr)


def fib4(n: int):
    a, b, c, d = 0, 0, 2, 0
    if n == 0:
        return a
    if n == 1:
        return b
    if n == 2:
        return c
    if n == 3:
        return d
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
    prod = 1
    for x in arr:
        prod *= (x > 0) - (x < 0)
    return sum(abs(x) for x in arr) * prod


def valid_date(date):
    if not date:
        return False
    parts = date.split('-')
    if len(parts) != 3:
        return False
    mm_s, dd_s, yyyy_s = parts
    if not (mm_s.isdigit() and dd_s.isdigit() and yyyy_s.isdigit()):
        return False
    mm = int(mm_s)
    dd = int(dd_s)
    if mm < 1 or mm > 12:
        return False
    if mm in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif mm in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    if dd < 1 or dd > max_day:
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
    return n % 2 == 0 and n >= 8


def match_parens(lst):
    def is_good(s):
        depth = 0
        for ch in s:
            if ch == '(':
                depth += 1
            else:
                depth -= 1
                if depth < 0:
                    return False
        return depth == 0
    a, b = lst
    if is_good(a + b) or is_good(b + a):
        return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    result = []
    for token in music_string.split():
        if token == 'o':
            result.append(4)
        elif token == 'o|':
            result.append(2)
        elif token == '.|':
            result.append(1)
    return result


def filter_integers(values: List) -> List[int]:
    return [x for x in values if isinstance(x, int) and not isinstance(x, bool)]


def digits(n):
    product = 1
    found_odd = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found_odd = True
    if not found_odd:
        return 0
    return product
