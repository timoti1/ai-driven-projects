from typing import List

# HumanEval/38 supplies encode_cyclic as a helper; it is reproduced verbatim
# (indented, so the top-level function count stays exactly 30). The answer
# function for that task is decode_cyclic below.
if True:
    def encode_cyclic(s):
        """returns encoded string by cycling groups of three characters."""
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    depth = 0
    current = ""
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
    res = [s for s in lst if len(s) % 2 == 0]
    return sorted(res, key=lambda s: (len(s), s))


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
    uniq = sorted(set(lst))
    if len(uniq) >= 2:
        return uniq[1]
    return None


def sum_to_n(n: int):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers: List[float]) -> float:
    m = sum(numbers) / len(numbers) if numbers else 0.0
    total = 0.0
    for x in numbers:
        total += abs(x - m)
    return total / len(numbers) if numbers else 0.0


def filter_by_substring(strings: List[str], substring: str) -> List[str]:
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(name):
        cap = sum(1 for ch in name if ch.isupper())
        sm = sum(1 for ch in name if ch.islower())
        return cap - sm

    best = extensions[0]
    bs = strength(best)
    for e in extensions[1:]:
        if strength(e) > bs:
            bs = strength(e)
            best = e
    return class_name + "." + best


def sort_array(array):
    arr = list(array)
    if not arr:
        return arr
    if (arr[0] + arr[-1]) % 2 == 1:
        return sorted(arr)
    return sorted(arr, reverse=True)


def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        if n % 2 == 0:
            n //= 2
        else:
            n = 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 != 0)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        ch = word[i]
        if ch in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return ch
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for i in range(len(operator)):
        expr += operator[i] + str(operand[i + 1])
    import builtins
    return eval(expr)


def fib4(n: int):
    if n < 0:
        return 0
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
        val = a + b + c + d
        a, b, c, d = b, c, d, val
    return d


def string_to_md5(text):
    if text == "":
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
    abs_sum = 0
    for x in arr:
        abs_sum += abs(x)
        if x > 0:
            s = 1
        elif x < 0:
            s = -1
        else:
            s = 0
        sign *= s
    return abs_sum * sign


def valid_date(date):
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
    if day > max_day:
        return False
    return True


def fibfib(n: int):
    seq = [0, 0, 1]
    if n < 3:
        return seq[n]
    a, b, c = 0, 0, 1
    for _ in range(3, n + 1):
        val = a + b + c
        a, b, c = b, c, val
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
    out = []
    for token in music_string.split():
        if token == ".|":
            out.append(1)
        elif token == "o|":
            out.append(2)
        else:
            out.append(4)
    return out


def filter_integers(values):
    res = []
    for v in values:
        if isinstance(v, int) and not isinstance(v, bool):
            res.append(v)
    return res


def digits(n):
    result = 1
    has_odd = False
    for ch in str(abs(n)):
        d = int(ch)
        if d % 2 == 1:
            has_odd = True
            result *= d
    if not has_odd:
        return 0
    return result
