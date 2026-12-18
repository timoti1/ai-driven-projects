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
    current = ""
    for ch in paren_string:
        if ch == '(':
            depth += 1
            current += ch
        elif ch == ')':
            depth -= 1
            current += ch
            if depth == 0:
                groups.append(current)
                current = ""
    return groups


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([x for x in lst if len(x) % 2 == 0], key=lambda x: (len(x), x))


def sum_product(numbers: List[int]):
    if not numbers:
        return (0, 1)
    prod = 1
    for n in numbers:
        prod *= n
    return (sum(numbers), prod)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    mn = min(numbers)
    mx = max(numbers)
    rng = mx - mn
    return [(x - mn) / rng for x in numbers]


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
    if len(lst) < 2:
        return None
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
    def strength(e):
        cap = sum(1 for ch in e if ch.isupper())
        sm = sum(1 for ch in e if ch.islower())
        return cap - sm
    best = max(extensions, key=lambda e: strength(e))
    return class_name + "." + best


def sort_array(array):
    if len(array) <= 1:
        return array
    if (array[0] + array[-1]) % 2 == 0:
        return sorted(array, reverse=True)
    return sorted(array)


def get_odd_collatz(n):
    seq = []
    while n != 1:
        seq.append(n)
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    seq.append(1)
    return sorted(set(x for x in seq if x % 2 == 1))


def get_closest_vowel(word):
    vowels = 'aeiouAEIOU'
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for i in range(len(operator)):
        expression += " " + operator[i] + " " + str(operand[i + 1])
    return eval(expression)


def fib4(n: int):
    if n < 2:
        return 0
    if n == 2:
        return 2
    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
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
    if not arr:
        return None
    sign = 1
    for x in arr:
        if x == 0:
            return 0
        if x < 0:
            sign *= -1
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    import re
    if not date:
        return False
    m = re.match(r'^(\d{1,2})-(\d{1,2})-(\d{4})$', date)
    if not m:
        return False
    mm, dd = int(m.group(1)), int(m.group(2))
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
    if n < 2:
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
    a, b = lst[0], lst[1]
    if a.count('(') + b.count('(') != a.count(')') + b.count(')'):
        return 'No'
    return 'Yes'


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


def filter_integers(values):
    return [v for v in values if isinstance(v, int)]


def digits(n):
    product = 1
    found_odd = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found_odd = True
    return product if found_odd else 0


if True:
    def encode_cyclic(s: str):
        """Helper provided in the prompt (HumanEval/38), kept module-level so
        solutions.py is self-contained."""
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)
