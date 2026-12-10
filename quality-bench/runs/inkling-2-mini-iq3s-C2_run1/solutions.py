from typing import List


def reverse_delete(s, c):
    chars = set(c)
    result = "".join(ch for ch in s if ch not in chars)
    return result, result == result[::-1]


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    groups = []
    depth = 0
    current = ""
    for ch in paren_string:
        if ch == ' ':
            continue
        current += ch
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0:
                groups.append(current)
                current = ""
    return groups


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    filtered = [w for w in lst if len(w) % 2 == 0]
    filtered.sort(key=lambda w: (len(w), w))
    return filtered


def sum_product(numbers: List[int]):
    prod = 1
    total = 0
    for x in numbers:
        total += x
        prod *= x
    return total, prod


def rescale_to_unit(numbers: List[float]) -> List[float]:
    mn = min(numbers)
    mx = max(numbers)
    if mx == mn:
        return [0.0 for _ in numbers]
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
    distinct = sorted(set(lst))
    if len(distinct) < 2:
        return None
    return distinct[1]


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
    result = list(array)
    if len(result) == 0:
        return result
    if (result[0] + result[-1]) % 2 == 1:
        result.sort()
    else:
        result.sort(reverse=True)
    return result


def get_odd_collatz(n):
    odds = set()
    while n != 1:
        if n % 2 == 1:
            odds.add(n)
        if n % 2 == 0:
            n //= 2
        else:
            n = 3 * n + 1
    odds.add(1)
    return sorted(odds)


def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    result = ""
    for i in range(1, len(word) - 1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            result = word[i]
    return result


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
    result = []
    for i in range(0, len(s), 3):
        group = s[i:i + 3]
        if len(group) == 3:
            result.append(group[-1] + group[:-1])
        else:
            result.append(group)
    return "".join(result)


def do_algebra(operator, operand):
    import ast
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += f" {op} {val}"
    tree = ast.parse(expr, mode='eval')
    allowed_nodes = (ast.Expression, ast.BinOp, ast.Constant, ast.Add, ast.Sub,
                     ast.Mult, ast.FloorDiv, ast.Pow, ast.UnaryOp, ast.USub, ast.UAdd)
    for node in ast.walk(tree):
        if not isinstance(node, allowed_nodes):
            raise ValueError("invalid expression")
    return eval(compile(tree, "<expr>", "eval"))


def fib4(n: int):
    if n < 0:
        return 0
    fib = [0, 0, 2, 0]
    if n < 4:
        return fib[n]
    for i in range(4, n + 1):
        fib.append(fib[i - 1] + fib[i - 2] + fib[i - 3] + fib[i - 4])
    return fib[n]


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
    if len(arr) == 0:
        return None
    sign_product = 1
    magnitude_sum = 0
    for x in arr:
        magnitude_sum += abs(x)
        if x > 0:
            sign_product *= 1
        elif x < 0:
            sign_product *= -1
        else:
            sign_product *= 0
    return magnitude_sum * sign_product


def valid_date(date):
    import re
    if not re.fullmatch(r"\d{2}-\d{2}-\d{4}", date):
        return False
    month = int(date[:2])
    day = int(date[3:5])
    year = int(date[6:])
    if month < 1 or month > 12:
        return False
    if month == 2:
        max_days = 29
    elif month in (1, 3, 5, 7, 8, 10, 12):
        max_days = 31
    else:
        max_days = 30
    if day < 1 or day > max_days:
        return False
    return True


def fibfib(n: int):
    if n < 0:
        return 0
    fib = [0, 0, 1]
    for i in range(3, n + 1):
        fib.append(fib[i - 1] + fib[i - 2] + fib[i - 3])
    return fib[n]


def count_distinct_characters(string: str) -> int:
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    a, b = lst
    for s in (a + b, b + a):
        depth = 0
        ok = True
        for ch in s:
            if ch == '(':
                depth += 1
            else:
                depth -= 1
            if depth < 0:
                ok = False
                break
        if ok and depth == 0:
            return 'Yes'
    return 'No'


def parse_music(music_string: str) -> List[int]:
    tokens = music_string.split()
    result = []
    for tok in tokens:
        if tok == 'o':
            result.append(4)
        elif tok == 'o|':
            result.append(2)
        elif tok == '.|':
            result.append(1)
    return result


def filter_integers(values):
    return [x for x in values if isinstance(x, int)]


def digits(n):
    product = 1
    has_odd = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            has_odd = True
    if not has_odd:
        return 0
    return product
