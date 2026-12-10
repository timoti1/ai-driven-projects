def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])

def filter_by_prefix(strings, prefix):
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string):
    groups = []
    depth = 0
    cur = ""
    for ch in paren_string:
        if ch == " ":
            continue
        cur += ch
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                groups.append(cur)
                cur = ""
    return groups

def strlen(string):
    return len(string)

def sorted_list_sum(lst):
    return sorted([w for w in lst if len(w) % 2 == 0], key=lambda w: (len(w), w))

def sum_product(numbers):
    total = 0
    prod = 1
    for n in numbers:
        total += n
        prod *= n
    return (total, prod)

def rescale_to_unit(numbers):
    lo, hi = min(numbers), max(numbers)
    return [(x - lo) / (hi - lo) for x in numbers]

def factorize(n):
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
    return uniq[1] if len(uniq) > 1 else None

def sum_to_n(n):
    return n * (n + 1) // 2

def mean_absolute_deviation(numbers):
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)

def filter_by_substring(strings, substring):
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
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    return sorted(array, reverse=True)

def get_odd_collatz(n):
    seq = [n]
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        seq.append(n)
    return sorted(x for x in seq if x % 2 == 1)

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""

def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for o, v in zip(operator, operand[1:]):
        expr += o + str(v)
    return eval(expr)

def fib4(n):
    seq = [0, 0, 2, 0]
    if n < 4:
        return seq[n]
    for i in range(4, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3] + seq[-4])
    return seq[n]

def string_to_md5(text):
    import hashlib
    if not text:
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
    sign = 1
    for x in arr:
        sign *= (x > 0) - (x < 0)
    return sign * sum(abs(x) for x in arr)

def valid_date(date):
    import re
    if not date:
        return False
    m = re.fullmatch(r"(\d{2})-(\d{2})-(\d{4})", date)
    if not m:
        return False
    mm, dd, yyyy = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if mm < 1 or mm > 12:
        return False
    if mm in (1, 3, 5, 7, 8, 10, 12):
        max_day = 31
    elif mm in (4, 6, 9, 11):
        max_day = 30
    else:
        max_day = 29
    return 1 <= dd <= max_day

def fibfib(n):
    seq = [0, 0, 1]
    if n < 3:
        return seq[n]
    for i in range(3, n + 1):
        seq.append(seq[-1] + seq[-2] + seq[-3])
    return seq[n]

def count_distinct_characters(string):
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    def good(s):
        depth = 0
        for ch in s:
            depth += 1 if ch == "(" else -1
            if depth < 0:
                return False
        return depth == 0
    return "Yes" if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else "No"

def parse_music(music_string):
    beats = {"o": 4, "o|": 2, ".|": 1}
    return [beats[t] for t in music_string.split()]

def filter_integers(values):
    return [x for x in values if type(x) == int]

def digits(n):
    prod = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            prod *= d
            found = True
    return prod if found else 0

if True:  # helper provided by the HumanEval/38 prompt
    def encode_cyclic(s):
        groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
        groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
        return "".join(groups)
