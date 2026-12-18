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
        if ch == ' ':
            continue
        if ch == '(':
            depth += 1
            current += ch
        elif ch == ')':
            depth -= 1
            current += ch
            if depth == 0:
                result.append(current)
                current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    even = [s for s in lst if len(s) % 2 == 0]
    return sorted(even, key=lambda x: (len(x), x))


def sum_product(numbers):
    if not numbers:
        return (0, 1)
    s = 0
    p = 1
    for x in numbers:
        s += x
        p *= x
    return (s, p)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
    if hi == lo:
        return [0.0 for _ in numbers]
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
    if not lst:
        return None
    smallest = min(lst)
    filtered = [x for x in lst if x > smallest]
    if not filtered:
        return None
    return min(filtered)


def sum_to_n(n: int):
    return sum(range(1, n + 1))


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
    best = max(extensions, key=strength)
    return class_name + "." + best


def sort_array(array):
    if len(array) <= 1:
        return list(array)
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    else:
        return sorted(array, reverse=True)


def get_odd_collatz(n):
    seq = []
    while n != 1:
        seq.append(n)
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
    seq.append(1)
    odds = [x for x in seq if x % 2 == 1]
    return sorted(odds)


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # cycle elements in each group. Unless group has fewer elements than 3.
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for i, op in enumerate(operator):
        expression += " " + op + " " + str(operand[i + 1])
    return eval(expression)


def fib4(n: int):
    if n == 0 or n == 1:
        return 0
    if n == 2:
        return 2
    if n == 3:
        return 0
    seq = [0, 0, 2, 0]
    for i in range(4, n + 1):
        seq.append(seq[i - 1] + seq[i - 2] + seq[i - 3] + seq[i - 4])
    return seq[n]


def string_to_md5(text):
    import hashlib
    if text == "":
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
    sign_product = 1
    magnitude_sum = 0
    for x in arr:
        if x > 0:
            sign_product *= 1
        elif x < 0:
            sign_product *= -1
        else:
            sign_product *= 0
        magnitude_sum += abs(x)
    return magnitude_sum * sign_product


def valid_date(date):
    import re
    if not isinstance(date, str) or not date:
        return False
    if not re.match(r'^\d{2}-\d{2}-\d{4}$', date):
        return False
    parts = date.split('-')
    month = int(parts[0])
    day = int(parts[1])
    if month < 1 or month > 12:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    if day < 1 or day > max_day:
        return False
    return True


def fibfib(n: int):
    if n == 0 or n == 1:
        return 0
    if n == 2:
        return 1
    seq = [0, 0, 1]
    for i in range(3, n + 1):
        seq.append(seq[i - 1] + seq[i - 2] + seq[i - 3])
    return seq[n]


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def is_good(s):
        balance = 0
        for ch in s:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                return False
        return balance == 0
    a, b = lst[0], lst[1]
    if is_good(a + b) or is_good(b + a):
        return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    mapping = {'o': 4, 'o|': 2, '.|': 1}
    tokens = music_string.split()
    return [mapping[t] for t in tokens]


def filter_integers(values):
    return [x for x in values if isinstance(x, int) and not isinstance(x, bool)]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0
