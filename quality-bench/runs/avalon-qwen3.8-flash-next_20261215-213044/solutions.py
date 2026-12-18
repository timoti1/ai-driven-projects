from typing import List


def reverse_delete(s, c):
    s = ''.join(ch for ch in s if ch not in c)
    return (s, s == s[::-1])


def filter_by_prefix(strings, prefix):
    return [s for s in strings if s.startswith(prefix)]


def separate_paren_groups(paren_string):
    result = []
    current = ''
    depth = 0
    for ch in paren_string:
        if ch == '(':
            depth += 1
            current += ch
        elif ch == ')':
            depth -= 1
            current += ch
            if depth == 0:
                result.append(current)
                current = ''
    return result


def strlen(string):
    return len(string)


def sorted_list_sum(lst):
    lst = [w for w in lst if len(w) % 2 == 0]
    return sorted(sorted(lst), key=len)


def sum_product(numbers):
    s = sum(numbers)
    p = 1
    for n in numbers:
        p *= n
    return (s, p)


def rescale_to_unit(numbers):
    mn, mx = min(numbers), max(numbers)
    return [(x - mn) / (mx - mn) for x in numbers]


def factorize(n):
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


def sum_to_n(n):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers):
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)


def filter_by_substring(strings, substring):
    return [s for s in strings if substring in s]


def Strongest_Extension(class_name, extensions):
    def strength(ext):
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        return cap - sm
    strongest = max(extensions, key=strength)
    return f"{class_name}.{strongest}"


def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)


def get_odd_collatz(n):
    seq = []
    while n != 1:
        if n % 2 == 1:
            seq.append(n)
            n = 3 * n + 1
        else:
            n //= 2
    seq.append(1)
    return sorted(seq)


def get_closest_vowel(word):
    vowels = 'aeiouAEIOU'
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def encode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [((group[2] + group[0:2]) if len(group) == 3 else group) for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
    return eval(expr)


def fib4(n):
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
    if text == '':
        return None
    return hashlib.md5(text.encode()).hexdigest()


def below_zero(operations):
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
    total = 0
    for x in arr:
        if x == 0:
            prod = 0
        elif x < 0:
            prod *= -1
        total += abs(x)
    return total * prod


def valid_date(date):
    try:
        date = date.strip()
        month, day, year = date.split('-')
        month, day, year = int(month), int(day), int(year)
        if month < 1 or month > 12:
            return False
        if month in [1, 3, 5, 7, 8, 10, 12] and day < 1 or day > 31:
            return False
        if month in [4, 6, 9, 11] and day < 1 or day > 30:
            return False
        if month == 2 and day < 1 or day > 29:
            return False
    except Exception:
        return False
    return True


def fibfib(n):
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


def count_distinct_characters(string):
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            if ch == '(':
                bal += 1
            else:
                bal -= 1
            if bal < 0:
                return False
        return bal == 0
    a, b = lst
    if good(a + b) or good(b + a):
        return 'Yes'
    return 'No'


def parse_music(music_string):
    legend = {'o': 4, 'o|': 2, '.|': 1}
    return [legend[t] for t in music_string.split(' ') if t]


def filter_integers(values):
    return [x for x in values if isinstance(x, int)]


def digits(n):
    product = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            product *= d
            found = True
    return product if found else 0
