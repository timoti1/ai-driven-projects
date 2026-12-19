from typing import List


def reverse_delete(s, c):
    result = ''.join(ch for ch in s if ch not in c)
    return (result, result == result[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = []
    depth = 0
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
                result.append(''.join(current))
                current = []
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([s for s in lst if len(s) % 2 == 0], key=lambda s: (len(s), s))


def sum_product(numbers: List[int]) -> List[int]:
    total = sum(numbers)
    product = 1
    for x in numbers:
        product *= x
    return (total, product)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    mn = min(numbers)
    mx = max(numbers)
    return [(x - mn) / (mx - mn) for x in numbers]


def factorize(n: int) -> List[int]:
    factors = []
    d = 2
    while n > 1:
        while n % d == 0:
            factors.append(d)
            n //= d
        d += 1
    return factors


def next_smallest(lst):
    values = sorted(set(lst))
    if len(values) < 2:
        return None
    return values[1]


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
    arr = list(array)
    if len(arr) < 2:
        return arr
    ascending = (arr[0] + arr[-1]) % 2 == 1
    return sorted(arr, reverse=not ascending)


def get_odd_collatz(n):
    seq = [n]
    while seq[-1] != 1:
        if seq[-1] % 2 == 0:
            seq.append(seq[-1] // 2)
        else:
            seq.append(3 * seq[-1] + 1)
    return sorted(x for x in seq if x % 2 == 1)


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 1, 0, -1):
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
    groups = [group[-1] + group[:-1] if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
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
    prev4 = [0, 0, 2, 0]
    for _ in range(4, n + 1):
        prev4.append(sum(prev4[-4:]))
    return prev4[-1]


def string_to_md5(text):
    import hashlib
    if not text:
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
    mag_sum = sum(abs(x) for x in arr)
    sign_prod = 1
    for x in arr:
        if x > 0:
            sign_prod *= 1
        elif x < 0:
            sign_prod *= -1
        else:
            sign_prod *= 0
    return mag_sum * sign_prod


def valid_date(date):
    if not isinstance(date, str) or len(date) != 10:
        return False
    parts = date.split('-')
    if len(parts) != 3:
        return False
    try:
        month = int(parts[0])
        day = int(parts[1])
        year = int(parts[2])
    except ValueError:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        if day > 31:
            return False
    elif month in (4, 6, 9, 11):
        if day > 30:
            return False
    else:
        if day > 29:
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
    s1, s2 = lst[0], lst[1]
    for combined in (s1 + s2, s2 + s1):
        depth = 0
        for ch in combined:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth < 0:
                    break
        else:
            if depth == 0:
                return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    beats = {'o': 4, 'o|': 2, '.|': 1}
    result = []
    for token in music_string.split():
        if token in beats:
            result.append(beats[token])
    return result


def filter_integers(values):
    return [v for v in values if type(v) == int]


def digits(n):
    result = 1
    found_odd = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            result *= d
            found_odd = True
    return result if found_odd else 0
