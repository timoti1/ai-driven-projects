from typing import List


def reverse_delete(s, c):
    result = ""
    for ch in s:
        if ch not in c:
            result += ch
    return (result, result == result[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = ""
    depth = 0
    for ch in paren_string:
        if ch == " ":
            continue
        current += ch
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                result.append(current)
                current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    filtered = [s for s in lst if len(s) % 2 == 0]
    return sorted(filtered, key=lambda s: (len(s), s))


def sum_product(numbers: List[int]):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
    return total, product


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
    if hi == lo:
        return [0.0 for _ in numbers]
    return [(x - lo) / (hi - lo) for x in numbers]


def factorize(n: int) -> List[int]:
    factors = []
    d = 2
    m = n
    while d * d <= m:
        while m % d == 0:
            factors.append(d)
            m //= d
        d += 1
    if m > 1:
        factors.append(m)
    return factors


def next_smallest(lst):
    unique = sorted(set(lst))
    if len(unique) < 2:
        return None
    return unique[1]


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    m = sum(numbers) / len(numbers)
    return sum(abs(x - m) for x in numbers) / len(numbers)


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(ext):
        cap = sum(1 for ch in ext if ch.isupper())
        sm = sum(1 for ch in ext if ch.islower())
        return cap - sm

    best = extensions[0]
    best_s = strength(best)
    for ext in extensions[1:]:
        s = strength(ext)
        if s > best_s:
            best, best_s = ext, s
    return "{}.{}".format(class_name, best)


def sort_array(array):
    result = list(array)
    if not result:
        return result
    if (result[0] + result[-1]) % 2 == 1:
        return sorted(result)
    return sorted(result, reverse=True)


def get_odd_collatz(n):
    seq = []
    x = n
    while True:
        seq.append(x)
        if x == 1:
            break
        x = x // 2 if x % 2 == 0 else 3 * x + 1
    return sorted(v for v in seq if v % 2 == 1)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    result = ""
    for i in range(0, len(s), 3):
        group = s[i:i + 3]
        if len(group) == 3:
            group = group[-1] + group[:-1]
        result += group
    return result


def do_algebra(operator, operand):
    ops = {
        "+": lambda a, b: a + b,
        "-": lambda a, b: a - b,
        "*": lambda a, b: a * b,
        "//": lambda a, b: a // b,
        "**": lambda a, b: a ** b,
    }
    expr = str(operand[0])
    for i in range(len(operator)):
        expr += operator[i] + str(operand[i + 1])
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
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def encode_cyclic(s: str):
    """
    returns encoded string by cycling groups of three characters.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # cycle elements in each group. Unless group has fewer elements than 3.
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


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
    product = 1
    for x in arr:
        if x > 0:
            sign = 1
        elif x < 0:
            sign = -1
        else:
            sign = 0
        product *= sign
        if product == 0:
            break
    return sum(abs(x) for x in arr) * product


def valid_date(date):
    if not date:
        return False
    if len(date) != 10:
        return False
    if date[2] != "-" or date[5] != "-":
        return False
    month_s, day_s, year_s = date[:2], date[3:5], date[6:]
    if not (month_s.isdigit() and day_s.isdigit() and year_s.isdigit()):
        return False
    month = int(month_s)
    day = int(day_s)
    if month < 1 or month > 12:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        if day < 1 or day > 31:
            return False
    elif month in (4, 6, 9, 11):
        if day < 1 or day > 30:
            return False
    else:
        if day < 1 or day > 29:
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
    def good(s):
        depth = 0
        for ch in s:
            if ch == "(":
                depth += 1
            else:
                depth -= 1
                if depth < 0:
                    return False
        return depth == 0

    if good(lst[0] + lst[1]) or good(lst[1] + lst[0]):
        return "Yes"
    return "No"


def parse_music(music_string: str) -> List[int]:
    beats = {"o": 4, "o|": 2, ".|": 1}
    return [beats[t] for t in music_string.split()]


def filter_integers(values: List) -> List[int]:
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
