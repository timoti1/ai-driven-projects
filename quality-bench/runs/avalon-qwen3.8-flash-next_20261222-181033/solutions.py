from typing import List


def get_closest_vowel(word):
    vowels = "AEIOUaeiou"
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    """
    takes as input string encoded with encode_cyclic function. Returns decoded string.
    """
    # split string to groups. Each of length 3.
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    # reverse the cycle in each group. Unless group has fewer elements than 3.
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expr = str(operand[0])
    for op, val in zip(operator, operand[1:]):
        expr += op + str(val)
    return eval(expr)


def match_parens(lst):
    def good(s):
        bal = 0
        for ch in s:
            bal += 1 if ch == '(' else -1
            if bal < 0:
                return False
        return bal == 0
    a, b = lst
    if good(a + b) or good(b + a):
        return 'Yes'
    return 'No'


def sum_squares(lst):
    import math
    return sum(int(math.ceil(x)) ** 2 for x in lst)


def numerical_letter_grade(grades):
    thresholds = [
        (4.0, "A+"), (3.7, "A"), (3.3, "A-"), (3.0, "B+"), (2.7, "B"),
        (2.3, "B-"), (2.0, "C+"), (1.7, "C"), (1.3, "C-"), (1.0, "D+"),
        (0.7, "D"), (0.0, "D-")
    ]
    result = []
    for g in grades:
        if g == 0.0:
            result.append("E")
            continue
        grade = "E"
        for thr, letter in thresholds:
            if g >= thr:
                grade = letter
                break
        result.append(grade)
    return result


def select_words(s, n):
    vowels = set("AEIOUaeiou")
    result = []
    for word in s.split():
        consonants = sum(1 for ch in word if ch not in vowels)
        if consonants == n:
            result.append(word)
    return result


def minPath(grid, k):
    n = len(grid)
    # locate the cell containing 1: lexicographically minimal path must start there
    start = None
    for i in range(n):
        for j in range(n):
            if grid[i][j] == 1:
                start = (i, j)
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    def dfs(pos, remaining, path):
        if remaining == 0:
            return list(path)
        i, j = pos
        neighbors = []
        for di, dj in dirs:
            ni, nj = i + di, j + dj
            if 0 <= ni < n and 0 <= nj < n:
                neighbors.append((grid[ni][nj], ni, nj))
        neighbors.sort()
        for val, ni, nj in neighbors:
            path.append(val)
            res = dfs((ni, nj), remaining - 1, path)
            if res is not None:
                return res
            path.pop()
        return None

    return dfs(start, k - 1, [1])


def hex_key(num):
    primes = set("2357BD")
    return sum(1 for ch in num if ch in primes)


def is_sorted(lst):
    for i in range(len(lst) - 1):
        if lst[i] > lst[i + 1]:
            return False
    for i in range(len(lst) - 2):
        if lst[i] == lst[i + 2]:
            return False
    return True


def double_the_difference(lst):
    return sum(x ** 2 for x in lst if x >= 0 and x % 2 == 1)


def search(lst):
    counts = {}
    for v in lst:
        counts[v] = counts.get(v, 0) + 1
    best = -1
    for v, c in counts.items():
        if v > 0 and c >= v and v > best:
            best = v
    return best


def check_dict_case(dict):
    if not dict:
        return False
    keys = list(dict.keys())
    if not all(isinstance(k, str) for k in keys):
        return False
    return all(k.islower() for k in keys) or all(k.isupper() for k in keys)


def tri(n):
    sequence = [1]
    for i in range(1, n + 1):
        if i % 2 == 0:
            sequence.append(1 + i // 2)
        elif i == 1:
            sequence.append(3)
        else:
            sequence.append(sequence[-1] + sequence[-2] + (1 + (i + 1) // 2))
    return sequence


def encrypt(s):
    result = []
    for c in s:
        if 'a' <= c <= 'z':
            result.append(chr((ord(c) - 97 + 4) % 26 + 97))
        elif 'A' <= c <= 'Z':
            result.append(chr((ord(c) - 65 + 4) % 26 + 65))
        else:
            result.append(c)
    return "".join(result)


def is_nested(string):
    # True iff there is a valid bracket subsequence containing nesting,
    # i.e. a subsequence "[[ ]]" exists: the 2nd '[' comes before the 2nd-to-last ']'
    open_pos = [i for i, c in enumerate(string) if c == '[']
    close_pos = [i for i, c in enumerate(string) if c == ']']
    if len(open_pos) < 2 or len(close_pos) < 2:
        return False
    return open_pos[1] < close_pos[-2]


def file_name_check(file_name):
    if file_name.count('.') != 1:
        return 'No'
    name, ext = file_name.split('.')
    if ext not in ['txt', 'exe', 'dll']:
        return 'No'
    if not name or not name[0].isalpha():
        return 'No'
    digits = sum(1 for ch in file_name if ch.isdigit())
    if digits > 3:
        return 'No'
    return 'Yes'


def simplify(x, n):
    from fractions import Fraction
    x_num, x_den = map(int, x.split('/'))
    n_num, n_den = map(int, n.split('/'))
    f = Fraction(x_num * n_num, x_den * n_den)
    return f.denominator == 1


def get_row(lst, x):
    coords = []
    for i, row in enumerate(lst):
        for j, val in enumerate(row):
            if val == x:
                coords.append((i, j))
    coords.sort(key=lambda c: (c[0], -c[1]))
    return coords


def total_match(lst1, lst2):
    if sum(len(s) for s in lst1) <= sum(len(s) for s in lst2):
        return lst1
    return lst2


def is_simple_power(x, n):
    if n == 1:
        return x == 1
    p = 0
    while n ** p < x:
        p += 1
    return n ** p == x


def bf(planet1, planet2):
    planets = ["Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune"]
    if planet1 not in planets or planet2 not in planets:
        return ()
    i1 = planets.index(planet1)
    i2 = planets.index(planet2)
    lo, hi = min(i1, i2), max(i1, i2)
    return tuple(planets[lo + 1:hi])


def odd_count(lst):
    res = []
    for s in lst:
        cnt = sum(1 for c in s if int(c) % 2 == 1)
        res.append(f"the number of odd elements {cnt}n the str{cnt}ng {cnt} of the {cnt}nput.")
    return res


def compare(game, guess):
    return [abs(g - s) for g, s in zip(guess, game)]


def by_length(arr):
    names = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five",
             6: "Six", 7: "Seven", 8: "Eight", 9: "Nine"}
    filtered = [x for x in arr if 1 <= x <= 9]
    return [names[x] for x in sorted(filtered, reverse=True)]


def multiply(a, b):
    return (abs(a) % 10) * (abs(b) % 10)


def intersection(interval1, interval2):
    start = max(interval1[0], interval2[0])
    end = min(interval1[1], interval2[1])
    length = end - start
    if length <= 1:
        return "NO"
    for d in range(2, int(length ** 0.5) + 1):
        if length % d == 0:
            return "NO"
    return "YES"


def any_int(x, y, z):
    for i in [x, y, z]:
        if isinstance(i, float) and not i.is_integer():
            return False
    return x + y == z or y + z == x or x + z == y


def maximum(arr, k):
    return sorted(sorted(arr, reverse=True)[:k])
