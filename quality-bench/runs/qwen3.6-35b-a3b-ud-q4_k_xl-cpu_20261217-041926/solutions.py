from typing import List

def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return (s, s == s[::-1])

def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:
    return [s for s in strings if s.startswith(prefix)]

def separate_paren_groups(paren_string: str) -> List[str]:
    result = []
    current = []
    depth = 0
    for ch in paren_string:
        if ch == ' ':
            continue
        if ch == '(':
            depth += 1
            current.append(ch)
        elif ch == ')':
            depth -= 1
            current.append(ch)
            if depth == 0:
                result.append(''.join(current))
                current = []
    return result

def strlen(string: str) -> int:
    return len(string)

def sorted_list_sum(lst):
    # Filter out odd-length strings
    filtered = [s for s in lst if len(s) % 2 == 0]
    # Sort by length, then alphabetically
    filtered.sort(key=lambda x: (len(x), x))
    return filtered

def sum_product(numbers):
    if not numbers:
        return (0, 1)
    s = sum(numbers)
    p = 1
    for n in numbers:
        p *= n
    return (s, p)

def rescale_to_unit(numbers: List[float]) -> List[float]:
    min_val = min(numbers)
    max_val = max(numbers)
    if max_val == min_val:
        return [0.0] * len(numbers)
    return [(x - min_val) / (max_val - min_val) for x in numbers]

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
    if len(lst) < 2:
        return None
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
    import math
    strongest = None
    max_strength = -float('inf')
    for ext in extensions:
        cap = sum(1 for c in ext if c.isupper())
        sm = sum(1 for c in ext if c.islower())
        strength = cap - sm
        if strength > max_strength:
            max_strength = strength
            strongest = ext
    return f"{class_name}.{strongest}"

def sort_array(array):
    if not array:
        return []
    if (array[0] + array[-1]) % 2 == 1:
        return sorted(array)
    else:
        return sorted(array, reverse=True)

def get_odd_collatz(n):
    odd_nums = []
    while n > 1:
        if n % 2 == 1:
            odd_nums.append(n)
        if n % 2 == 0:
            n = n // 2
        else:
            n = 3 * n + 1
    odd_nums.append(1)
    return sorted(odd_nums)

def get_closest_vowel(word):
    if len(word) < 4:
        return ""
    vowels = set('aeiouAEIOU')
    consonants = set('bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ')
    for i in range(len(word) - 2, 1, -1):
        if word[i] in vowels and word[i-1] in consonants and word[i+1] in consonants:
            return word[i]
    return ""

def encode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)

def do_algebra(operator, operand):
    result = operand[0]
    for i, op in enumerate(operator):
        if op == '+':
            result += operand[i + 1]
        elif op == '-':
            result -= operand[i + 1]
        elif op == '*':
            result *= operand[i + 1]
        elif op == '//':
            result //= operand[i + 1]
        elif op == '**':
            result **= operand[i + 1]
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
    product = 1
    for x in arr:
        if x > 0:
            product *= 1
        elif x < 0:
            product *= -1
        else:
            return 0
    total = sum(abs(x) for x in arr)
    return product * total

def valid_date(date):
    parts = date.split('-')
    if len(parts) != 3:
        return False
    if len(parts[0]) != 2 or len(parts[1]) != 2 or len(parts[2]) != 4:
        return False
    try:
        month, day, year = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        return False
    if month < 1 or month > 12:
        return False
    if day < 1:
        return False
    days_in_month = [0, 31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if day > days_in_month[month]:
        return False
    return True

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
    return n >= 8 and n % 2 == 0

def match_parens(lst):
    a, b = lst[0], lst[1]
    for combo in [a + b, b + a]:
        balance = 0
        ok = True
        for ch in combo:
            if ch == '(':
                balance += 1
            else:
                balance -= 1
            if balance < 0:
                ok = False
                break
        if ok and balance == 0:
            return 'Yes'
    return 'No'

def parse_music(music_string: str) -> List[int]:
    notes = music_string.split()
    result = []
    for note in notes:
        if note == 'o':
            result.append(4)
        elif note == 'o|':
            result.append(2)
        elif note == '.|':
            result.append(1)
    return result

def filter_integers(values: List[Any]) -> List[int]:
    return [v for v in values if isinstance(v, int) and not isinstance(v, bool)]

def digits(n):
    product = 1
    found_odd = False
    while n > 0:
        d = n % 10
        if d % 2 == 1:
            product *= d
            found_odd = True
        n //= 10
    return product if found_odd else 0
