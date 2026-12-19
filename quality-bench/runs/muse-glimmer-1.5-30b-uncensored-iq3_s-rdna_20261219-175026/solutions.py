def reverse_delete(s, c):
    result = "".join(ch for ch in s if ch not in c)
    return (result, result == result[::-1])

def filter_by_prefix(strings, prefix):
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string):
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

def strlen(string):
    return len(string)

def sorted_list_sum(lst):
    filtered = [s for s in lst if len(s) % 2 == 0]
    return sorted(filtered, key=lambda s: (len(s), s))

def sum_product(numbers):
    s = 0
    p = 1
    for n in numbers:
        s += n
        p *= n
    return (s, p)

def rescale_to_unit(numbers):
    if not numbers:
        return []
    lo = min(numbers)
    hi = max(numbers)
    if hi == lo:
        return [0.0 for _ in numbers]
    return [(x - lo) / (hi - lo) for x in numbers]

def factorize(n):
    result = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            result.append(d)
            n //= d
        else:
            d += 1
    if n > 1:
        result.append(n)
    return result

def next_smallest(lst):
    uniq = sorted(set(lst))
    if len(uniq) < 2:
        return None
    return uniq[1]

def sum_to_n(n):
    return n * (n + 1) // 2

def mean_absolute_deviation(numbers):
    if not numbers:
        return 0.0
    mean = sum(numbers) / len(numbers)
    return sum(abs(x - mean) for x in numbers) / len(numbers)

def filter_by_substring(strings, substring):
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
    return class_name + "." + best

def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    else:
        return sorted(array, reverse=True)

def get_odd_collatz(n):
    seq = []
    while n != 1:
        seq.append(n)
        if n % 2 == 0:
            n //= 2
        else:
            n = 3 * n + 1
    seq.append(1)
    return sorted(set(x for x in seq if x % 2 == 1))

def get_closest_vowel(word):
    vowels = set("aeiouAEIOU")
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""

def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1:] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += " " + op + " " + str(val)
    return eval(expr)

def fib4(n):
    if n < 4:
        return [0, 0, 2, 0][n]
    seq = [0, 0, 2, 0]
    for i in range(4, n + 1):
        seq.append(seq[i - 1] + seq[i - 2] + seq[i - 3] + seq[i - 4])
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
    sign_product = 1
    for x in arr:
        if x == 0:
            sign_product = 0
        elif x < 0:
            sign_product *= -1
    return sign_product * sum(abs(x) for x in arr)

def valid_date(date):
    if not date:
        return False
    try:
        parts = date.split("-")
        if len(parts) != 3:
            return False
        month = int(parts[0])
        day = int(parts[1])
        year = int(parts[2])
    except Exception:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    if month in (1, 3, 5, 7, 8, 10, 12) and day > 31:
        return False
    if month in (4, 6, 9, 11) and day > 30:
        return False
    if month == 2 and day > 29:
        return False
    return True

def fibfib(n):
    if n < 3:
        return [0, 0, 1][n]
    seq = [0, 0, 1]
    for i in range(3, n + 1):
        seq.append(seq[i - 1] + seq[i - 2] + seq[i - 3])
    return seq[n]

def count_distinct_characters(string):
    return len(set(string.lower()))

def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    def is_good(s):
        bal = 0
        for ch in s:
            if ch == "(":
                bal += 1
            else:
                bal -= 1
                if bal < 0:
                    return False
        return bal == 0
    if len(lst) != 2:
        return "No"
    return "Yes" if is_good(lst[0] + lst[1]) or is_good(lst[1] + lst[0]) else "No"

def parse_music(music_string):
    mapping = {"o": 4, "o|": 2, ".|": 1}
    if not music_string:
        return []
    return [mapping[note] for note in music_string.split()]

def filter_integers(values):
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]

def digits(n):
    result = 1
    found = False
    for ch in str(n):
        d = int(ch)
        if d % 2 == 1:
            result *= d
            found = True
    return result if found else 0

def encode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)
