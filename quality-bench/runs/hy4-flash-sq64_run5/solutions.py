from typing import List


def reverse_delete(s, c):
    result = "".join(ch for ch in s if ch not in c)
    return (result, result == result[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    depth = 0
    current = []
    for ch in paren_string:
        if ch == ' ':
            continue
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
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))


def sum_product(numbers: List[int]):
    result = []
    product = 1
    total = 0
    for n in numbers:
        product *= n
        total += n
    return (total, product)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    low = min(numbers)
    high = max(numbers)
    span = high - low
    return [(x - low) / span for x in numbers]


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
    def strength(name):
        cap = sum(1 for ch in name if ch.isupper())
        sm = sum(1 for ch in name if ch.islower())
        return cap - sm
    best = max(range(len(extensions)), key=lambda i: strength(extensions[i]))
    return class_name + '.' + extensions[best]


def sort_array(array):
    if len(array) <= 1:
        return list(array)
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)


def get_odd_collatz(n):
    sequence = [n]
    while n != 1:
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
        sequence.append(n)
    return sorted({x for x in sequence if x % 2 == 1})


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    consonants = set('bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ')
    for i in range(len(word) - 3, -1, -1):
        if word[i] in consonants and word[i + 1] in vowels and word[i + 2] in consonants:
            return word[i + 1]
    return ''


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return ''.join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += ' ' + op + ' ' + str(val)
    return eval(expr)


def fib4(n: int):
    if n == 0 or n == 1 or n == 3:
        return 0
    if n == 2:
        return 2
    a, b, c, d = 0, 0, 2, 0
    for _ in range(3, n):
        a, b, c, d = b, c, d, a + b + c + d
    return d


def string_to_md5(text):
    import hashlib
    if text == '':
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
    if len(arr) == 0:
        return None
    sign = 1
    for x in arr:
        if x > 0:
            sign *= 1
        elif x < 0:
            sign *= -1
        else:
            sign *= 0
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    try:
        parts = date.split('-')
        if len(parts) != 3:
            return False
        m, d, y = parts
        if len(m) != 2 or len(d) != 2 or len(y) != 4:
            return False
        m, d, y = int(m), int(d), int(y)
        if m < 1 or m > 12 or d < 1:
            return False
        if m in (4, 6, 9, 11):
            return d <= 30
        if m == 2:
            return d <= 29
        return d <= 31
    except ValueError:
        return False


def fibfib(n: int):
    if n == 0 or n == 1:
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
    def is_balanced(s):
        depth = 0
        for ch in s:
            if ch == '(':
                depth += 1
            else:
                depth -= 1
            if depth < 0:
                return False
        return depth == 0
    return 'Yes' if is_balanced(lst[0] + lst[1]) or is_balanced(lst[1] + lst[0]) else 'No'


def parse_music(music_string: str) -> List[int]:
    beats = {'o': 4, 'o|': 2, '.|': 1}
    return [beats[token] for token in music_string.split()]


def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    prod = 1
    found = False
    while n > 0:
        digit = n % 10
        if digit % 2 == 1:
            prod *= digit
            found = True
        n //= 10
    return prod if found else 0


# The prompt for HumanEval/38 already provides its helper
# def encode_cyclic(s: str) with a full body; only decode_cyclic is implemented above.
