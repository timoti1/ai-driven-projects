from typing import List


def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])


def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string: str) -> List[str]:
    paren_string = paren_string.replace(" ", "")
    result = []
    current = ""
    depth = 0
    for ch in paren_string:
        if ch == '(':
            depth += 1
        current += ch
        if ch == ')':
            depth -= 1
            if depth == 0:
                result.append(current)
                current = ""
    return result


def strlen(string: str) -> int:
    return len(string)


def sorted_list_sum(lst):
    lst = sorted([w for w in lst if len(w) % 2 == 0], key=lambda x: (len(x), x))
    return lst


def sum_product(numbers: List[int]):
    total = 0
    product = 1
    for n in numbers:
        total += n
        product *= n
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
    uniq = sorted(set(lst))
    if len(uniq) < 2:
        return None
    return uniq[1]


def sum_to_n(n: int):
    return sum(range(1, n + 1))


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

    best = extensions[0]
    for e in extensions[1:]:
        if strength(e) > strength(best):
            best = e
    return class_name + "." + best


def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 0:
        return sorted(array, reverse=True)
    return sorted(array)


def get_odd_collatz(n):
    odd = []
    while n != 1:
        if n % 2 == 1:
            odd.append(n)
            n = 3 * n + 1
        else:
            n = n // 2
    odd.append(1)
    return sorted(odd)


def get_closest_vowel(word):
    vowels = set('aeiouAEIOU')
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    # helper given in the task prompt (kept nested so the top-level count stays 30)
    def encode_cyclic(s):
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)

    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[2] + group[:2]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, num in zip(operator, operand[1:]):
        expr += op + str(num)
    return eval(expr)


def fib4(n: int):
    if n == 0 or n == 1:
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
        if x == 0:
            prod = 0
        elif x < 0:
            prod *= -1
    return sum(abs(x) for x in arr) * prod


def valid_date(date):
    if not date:
        return False
    parts = date.split("-")
    if len(parts) != 3:
        return False
    try:
        mm, dd, yy = (int(p) for p in parts)
    except ValueError:
        return False
    if yy < 0:
        return False
    if not 1 <= mm <= 12:
        return False
    if mm == 2:
        return 1 <= dd <= 29
    if mm in (4, 6, 9, 11):
        return 1 <= dd <= 30
    return 1 <= dd <= 31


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
    return n % 2 == 0 and n >= 8


def match_parens(lst):
    def check(s):
        depth = 0
        for ch in s:
            depth += 1 if ch == "(" else -1
            if depth < 0:
                return False
        return depth == 0

    a, b = lst
    return "Yes" if check(a + b) or check(b + a) else "No"


def parse_music(music_string: str) -> List[int]:
    legend = {"o": 4, "o|": 2, ".|": 1}
    return [legend[note] for note in music_string.split(" ") if note]


def filter_integers(values):
    return [x for x in values if isinstance(x, int)]


def digits(n):
    product = 0
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product = d if product == 0 else product * d
    return product
