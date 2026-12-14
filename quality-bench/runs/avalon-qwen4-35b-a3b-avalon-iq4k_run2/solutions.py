from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    paren_string = paren_string.replace(" ", "")
    groups = []
    depth = 0
    start = 0
    for i, ch in enumerate(paren_string):
        if ch == '(':
            if depth == 0:
                start = i
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                groups.append(paren_string[start:i + 1])
    return groups


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))


def sum_product(numbers: List[int]):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
    return (total, product)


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
        cap = sum(1 for ch in ext if ch.isupper())
        sm = sum(1 for ch in ext if ch.islower())
        return cap - sm
    best = max(extensions, key=strength)
    return f"{class_name}.{best}"


def sort_array(array):
    if not array:
        return []
    result = array.copy()
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(result)
    else:
        return sorted(result, reverse=True)


def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 == 1)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 1, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for op, num in zip(operator, operand[1:]):
        expression += op + str(num)
    return eval(expression)


def fib4(n: int):
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    for i in range(4, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3] + seq[-4])
    return seq[n]


def string_to_md5(text):
    if not text:
        return None
    import hashlib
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
    for x in arr:
        if x > 0:
            sign *= 1
        elif x < 0:
            sign *= -1
        else:
            sign = 0
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    import re
    if not date:
        return False
    m = re.fullmatch(r'(\d{2})-(\d{2})-(\d{4})', date)
    if not m:
        return False
    month, day, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if month < 1 or month > 12:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    return 1 <= day <= max_day


def fibfib(n: int):
    seq = [0, 0, 1]
    if n < 3:
        return seq[n]
    for i in range(3, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3])
    return seq[n]


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    for order in (lst, lst[::-1]):
        depth = 0
        good = True
        for ch in order[0] + order[1]:
            if ch == '(':
                depth += 1
            else:
                depth -= 1
                if depth < 0:
                    good = False
                    break
        if good and depth == 0:
            return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    notes = []
    for token in music_string.split():
        if token == 'o':
            notes.append(4)
        elif token == 'o|':
            notes.append(2)
        elif token == '.|':
            notes.append(1)
    return notes


def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0


def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # cycle elements in each group. Unless group has fewer elements than 3.
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
