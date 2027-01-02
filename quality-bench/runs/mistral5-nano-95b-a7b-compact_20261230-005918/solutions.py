def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word) - 2, 0, -1):
        if word[i] in vowels and word[i - 1] not in vowels and word[i + 1] not in vowels:
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[2] + group[:2]) if len(group) == 3 else group for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    values = list(operand)
    ops = list(operator)

    def evaluate(level):
        if level == 1:
            result = values[0]
            for op, value in zip(ops, values[1:]):
                if op == "+":
                    result += value
                else:
                    result -= value
            return result

        # Reduce multiplication, floor division, and exponentiation first.
        i = 0
        while i < len(ops):
            op = ops[i]
            if op in ("*", "//", "**"):
                left, right = values[i], values[i + 1]
                if op == "*":
                    value = left * right
                elif op == "//":
                    value = left // right
                else:
                    value = left ** right
                values[i] = value
                del values[i + 1]
                del ops[i]
            else:
                i += 1
        return evaluate(1)

    # Exponentiation is right associative; reduce other higher-precedence
    # operators from left to right before evaluating addition/subtraction.
    for op in ("*", "//"):
        while op in ops:
            i = ops.index(op)
            if op == "*":
                values[i] *= values[i + 1]
            else:
                values[i] //= values[i + 1]
            del ops[i]
            del values[i + 1]
    if "**" in ops:
        i = len(ops) - 1 - ops[::-1].index("**")
        values[i] = values[i] ** values[i + 1]
        del ops[i]
        del values[i + 1]
        while "**" in ops:
            i = ops.index("**")
            values[i] = values[i] ** values[i + 1]
            del ops[i]
            del values[i + 1]
    while "+" in ops or "-" in ops:
        i = 0
        while i < len(ops):
            if ops[i] in ("+", "-"):
                if ops[i] == "+":
                    values[i] += values[i + 1]
                else:
                    values[i] -= values[i + 1]
                del ops[i]
                del values[i + 1]
            else:
                i += 1
    return values[0]


def match_parens(lst):
    def good(s):
        balance = 0
        for ch in s:
            balance += 1 if ch == "(" else -1
            if balance < 0:
                return False
        return balance == 0

    return "Yes" if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else "No"


def sum_squares(lst):
    import math
    return sum(math.ceil(x) ** 2 for x in lst)


def numerical_letter_grade(grades):
    result = []
    for gpa in grades:
        if gpa == 4.0:
            result.append("A+")
        elif gpa > 3.7:
            result.append("A")
        elif gpa > 3.3:
            result.append("A-")
        elif gpa > 3.0:
            result.append("B+")
        elif gpa > 2.7:
            result.append("B")
        elif gpa > 2.3:
            result.append("B-")
        elif gpa > 2.0:
            result.append("C+")
        elif gpa > 1.7:
            result.append("C")
        elif gpa > 1.3:
            result.append("C-")
        elif gpa > 1.0:
            result.append("D+")
        elif gpa > 0.7:
            result.append("D")
        elif gpa > 0.0:
            result.append("D-")
        else:
            result.append("E")
    return result


def select_words(s, n):
    vowels = "aeiouAEIOU"
    return [word for word in s.split() if sum(ch not in vowels for ch in word) == n]


def minPath(grid, k):
    n = len(grid)
    if k == 1:
        return [min(cell[0] for cell in grid)]
    paths = {(i, j): (grid[i][j],) for i in range(n) for j in range(n)}
    for _ in range(2, k + 1):
        candidates = {}
        for (i, j), path in paths.items():
            for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                if 0 <= ni < n and 0 <= nj < n:
                    candidate = path + (grid[ni][nj],)
                    if (ni, nj) not in candidates or candidate < candidates[(ni, nj)]:
                        candidates[(ni, nj)] = candidate
        paths = candidates
    return list(min(paths.values()))


def hex_key(num):
    return sum(ch in "23579BD" for ch in num)


def is_sorted(lst):
    counts = {}
    for x in lst:
        counts[x] = counts.get(x, 0) + 1
        if counts[x] > 2:
            return False
    return all(lst[i] <= lst[i + 1] for i in range(len(lst) - 1))


def double_the_difference(lst):
    return sum(x * x for x in lst if isinstance(x, int) and not isinstance(x, bool) and x >= 0 and x % 2 == 1)


def search(lst):
    counts = {}
    for x in lst:
        counts[x] = counts.get(x, 0) + 1
    valid = [x for x, count in counts.items() if count >= x]
    return max(valid) if valid else -1


def check_dict_case(dict):
    if not dict:
        return False
    keys = list(dict.keys())
    if not all(isinstance(key, str) for key in keys):
        return False
    return all(key.islower() for key in keys) or all(key.isupper() for key in keys)


def tri(n):
    values = [1, 3]
    for i in range(2, n + 1):
        if i % 2 == 0:
            values.append(1 + i // 2)
        else:
            values.append(values[i - 1] + values[i - 2] + (1 + (i + 1) // 2))
    return values[:n + 1]


def encrypt(s):
    result = []
    for ch in s:
        if ch.isalpha():
            base = ord('a') if ch.islower() else ord('A')
            result.append(chr((ord(ch) - base + 4) % 26 + base))
        else:
            result.append(ch)
    return ''.join(result)


def is_nested(string):
    stack = []
    for ch in string:
        if ch == '[':
            stack.append(False)
        elif stack:
            has_child = stack.pop()
            if has_child:
                return True
            if stack:
                stack[-1] = True
    return False


def file_name_check(file_name):
    if file_name.count('.') != 1:
        return 'No'
    prefix, suffix = file_name.split('.')
    if not prefix or prefix[0] not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ':
        return 'No'
    if suffix not in ('txt', 'exe', 'dll'):
        return 'No'
    if sum(ch.isdigit() for ch in file_name) > 3:
        return 'No'
    return 'Yes'


def simplify(x, n):
    xn, xd = map(int, x.split('/'))
    nn, nd = map(int, n.split('/'))
    return (xn * nn) % (xd * nd) == 0


def get_row(lst, x):
    coordinates = []
    for i, row in enumerate(lst):
        columns = sorted((j for j, value in enumerate(row) if value == x), reverse=True)
        coordinates.extend((i, j) for j in columns)
    return coordinates


def total_match(lst1, lst2):
    if sum(len(s) for s in lst1) <= sum(len(s) for s in lst2):
        return lst1
    return lst2


def is_simple_power(x, n):
    if x == 1:
        return True
    if n <= 1:
        return False
    while x % n == 0:
        x //= n
    return x == 1


def bf(planet1, planet2):
    planets = ("Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune")
    if planet1 not in planets or planet2 not in planets:
        return ()
    first, second = sorted((planets.index(planet1), planets.index(planet2)))
    return planets[first + 1:second]


def odd_count(lst):
    result = []
    for s in lst:
        count = sum(ch in "13579" for ch in s)
        result.append("the number of odd elements " + str(count) + "n the str" + str(count) + "ng " + str(count) + " of the " + str(count) + "nput.")
    return result


def compare(game, guess):
    return [abs(g - s) for s, g in zip(game, guess)]


def by_length(arr):
    names = ("One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")
    values = sorted(x for x in arr if 1 <= x <= 9)
    return [names[x - 1] for x in reversed(values)]


def multiply(a, b):
    return (abs(a) % 10) * (abs(b) % 10)


def intersection(interval1, interval2):
    start = max(interval1[0], interval2[0])
    end = min(interval1[1], interval2[1])
    length = max(0, end - start)
    if length < 2:
        return "NO"
    for divisor in range(2, int(length ** 0.5) + 1):
        if length % divisor == 0:
            return "NO"
    return "YES"


def any_int(x, y, z):
    if not all(isinstance(v, int) and not isinstance(v, bool) for v in (x, y, z)):
        return False
    return x == y + z or y == x + z or z == x + y


def maximum(arr, k):
    if k == 0:
        return []
    return sorted(arr)[-k:]
