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
        if ch == "(":
            depth += 1
            current += ch
        elif ch == ")":
            if depth > 0:
                depth -= 1
                current += ch
        elif ch == " ":
            continue
        if depth == 0 and current:
            result.append(current)
            current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))


def sum_product(numbers):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
    return (total, product)


def rescale_to_unit(numbers: List[float]) -> List[float]:
    lo = min(numbers)
    hi = max(numbers)
    if hi == lo:
        return [0.0 for _ in numbers]
    return [(x - lo) / (hi - lo) for x in numbers]


def factorize(n: int) -> List[int]:
    factors = []
    d = 2
    num = n
    while d * d <= num:
        while num % d == 0:
            factors.append(d)
            num //= d
        d += 1
    if num > 1:
        factors.append(num)
    return factors


def next_smallest(lst):
    uniq = sorted(set(lst))
    if len(uniq) < 2:
        return None
    return uniq[1]


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    if not numbers:
        return 0.0
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    best = None
    best_strength = None
    for ext in extensions:
        cap = sum(1 for ch in ext if ch.isupper())
        small = sum(1 for ch in ext if ch.islower())
        strength = cap - small
        if best_strength is None or strength > best_strength:
            best_strength = strength
            best = ext
    return f"{class_name}.{best}"


def sort_array(array):
    result = list(array)
    if not result:
        return result
    if (result[0] + result[-1]) % 2 != 0:
        return sorted(result)
    return sorted(result, reverse=True)


def get_odd_collatz(n):
    current = n
    odds = []
    while current != 1:
        if current % 2 != 0:
            odds.append(current)
        if current % 2 == 0:
            current = current // 2
        else:
            current = 3 * current + 1
    odds.append(1)
    return sorted(odds)


def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word) - 1, 0, -1):
        ch = word[i]
        if ch in vowels:
            left = word[i - 1]
            if i + 1 >= len(word):
                continue
            right = word[i + 1]
            if left not in vowels and right not in vowels:
                return ch
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    ops = list(operator)
    nums = list(operand)
    # exponentiation first (right to left)
    i = 0
    while i < len(ops):
        if ops[i] == "**":
            nums[i] = nums[i] ** nums[i + 1]
            del ops[i]
            del nums[i + 1]
        else:
            i += 1
    # multiplication and floor division
    i = 0
    while i < len(ops):
        if ops[i] in ("*", "//"):
            if ops[i] == "*":
                nums[i] = nums[i] * nums[i + 1]
            else:
                nums[i] = nums[i] // nums[i + 1]
            del ops[i]
            del nums[i + 1]
        else:
            i += 1
    # addition and subtraction
    result = nums[0]
    for op, val in zip(ops, nums[1:]):
        if op == "+":
            result += val
        elif op == "-":
            result -= val
    return result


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
    if not text:
        return None
    return hashlib.md5(text.encode("utf-8")).hexdigest()


def encode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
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
    sign = 1
    for x in arr:
        if x > 0:
            s = 1
        elif x < 0:
            s = -1
        else:
            s = 0
        sign *= s
    return sign * sum(abs(x) for x in arr)


def valid_date(date):
    if not date:
        return False
    parts = date.split("-")
    if len(parts) != 3:
        return False
    for p in parts:
        if not p.isdigit():
            return False
    month = int(parts[0])
    day = int(parts[1])
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif month in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    return day <= max_day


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

    a, b = lst[0], lst[1]
    if good(a + b) or good(b + a):
        return "Yes"
    return "No"


def parse_music(music_string: str) -> List[int]:
    result = []
    for token in music_string.split():
        if token == "o":
            result.append(4)
        elif token == "o|":
            result.append(2)
        elif token == ".|":
            result.append(1)
    return result


def filter_integers(values) -> List[int]:
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 != 0:
            product *= d
            found = True
    return product if found else 0
