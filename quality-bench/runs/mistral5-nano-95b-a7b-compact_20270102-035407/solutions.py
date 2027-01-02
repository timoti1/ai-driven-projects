def get_closest_vowel(word):
    vowels = "aeiouAEIOU"
    for i in range(len(word) - 2, 0, -1):
        if (word[i] in vowels and word[i - 1] not in vowels
                and word[i + 1] not in vowels):
            return word[i]
    return ""


def decode_cyclic(s: str):
    groups = [s[(3 * i):min((3 * i + 3), len(s))]
              for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group
              for group in groups]
    return "".join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for op, value in zip(operator, operand[1:]):
        expression += " " + op + " " + str(value)
    return eval(expression, {"__builtins__": {}}, {})


def match_parens(lst):
    def good(s):
        balance = 0
        for char in s:
            balance += 1 if char == "(" else -1
            if balance < 0:
                return False
        return balance == 0

    return "Yes" if good(lst[0] + lst[1]) or good(lst[1] + lst[0]) else "No"


def sum_squares(lst):
    import math
    return sum(math.ceil(value) ** 2 for value in lst)


def numerical_letter_grade(grades):
    result = []
    for grade in grades:
        if grade == 4.0:
            letter = "A+"
        elif grade > 3.7:
            letter = "A"
        elif grade > 3.3:
            letter = "A-"
        elif grade > 3.0:
            letter = "B+"
        elif grade > 2.7:
            letter = "B"
        elif grade > 2.3:
            letter = "B-"
        elif grade > 2.0:
            letter = "C+"
        elif grade > 1.7:
            letter = "C"
        elif grade > 1.3:
            letter = "C-"
        elif grade > 1.0:
            letter = "D+"
        elif grade > 0.7:
            letter = "D"
        elif grade > 0.0:
            letter = "D-"
        else:
            letter = "E"
        result.append(letter)
    return result


def select_words(s, n):
    vowels = "aeiouAEIOU"
    return [word for word in s.split()
            if sum(char not in vowels for char in word) == n]


def minPath(grid, k):
    n = len(grid)
    position = next((r, c) for r in range(n) for c in range(n)
                    if grid[r][c] == 1)
    r, c = position
    neighbors = []
    if r > 0:
        neighbors.append(grid[r - 1][c])
    if r + 1 < n:
        neighbors.append(grid[r + 1][c])
    if c > 0:
        neighbors.append(grid[r][c - 1])
    if c + 1 < n:
        neighbors.append(grid[r][c + 1])
    second = min(neighbors)
    if k == 1:
        return [1]
    if k == 2:
        return [1, second]
    return [1, second, 1] + [1, second] * ((k - 3) // 2) + ([1] if k % 2 == 0 else [])


def hex_key(num):
    return sum(char in "2357BD" for char in num)


def is_sorted(lst):
    counts = {}
    for value in lst:
        counts[value] = counts.get(value, 0) + 1
        if counts[value] > 2:
            return False
    return all(lst[i] <= lst[i + 1] for i in range(len(lst) - 1))


def double_the_difference(lst):
    return sum(value ** 2 for value in lst
               if isinstance(value, int) and value > 0 and value % 2 == 1)


def search(lst):
    frequencies = {}
    for value in lst:
        frequencies[value] = frequencies.get(value, 0) + 1
    valid = [value for value, frequency in frequencies.items()
             if value > 0 and frequency >= value]
    return max(valid) if valid else -1


def check_dict_case(dict):
    if not dict:
        return False
    if not all(isinstance(key, str) for key in dict):
        return False
    return (all(key.islower() for key in dict)
            or all(key.isupper() for key in dict))


def tri(n):
    if n == 0:
        return [1]
    sequence = [1, 3, 2]
    for i in range(3, n + 1):
        if i % 2 == 0:
            sequence.append(1 + i // 2)
        else:
            sequence.append(sequence[i - 1] + sequence[i - 2]
                            + 1 + (i + 1) // 2)
    return sequence[:n + 1]


def encrypt(s):
    result = []
    for char in s:
        if "a" <= char <= "z":
            result.append(chr((ord(char) - ord("a") + 4) % 26 + ord("a")))
        elif "A" <= char <= "Z":
            result.append(chr((ord(char) - ord("A") + 4) % 26 + ord("A")))
        else:
            result.append(char)
    return "".join(result)


def is_nested(string):
    first = string.find("[")
    if first == -1:
        return False
    second = string.find("[", first + 1)
    if second == -1:
        return False
    third = string.find("]", second + 1)
    if third == -1:
        return False
    return string.find("]", third + 1) != -1


def file_name_check(file_name):
    if file_name.count(".") != 1:
        return "No"
    prefix, extension = file_name.split(".")
    if (not prefix or not ("a" <= prefix[0] <= "z"
                           or "A" <= prefix[0] <= "Z")):
        return "No"
    if extension not in ["txt", "exe", "dll"]:
        return "No"
    if sum(char in "0123456789" for char in file_name) > 3:
        return "No"
    return "Yes"


def simplify(x, n):
    x_num, x_den = map(int, x.split("/"))
    n_num, n_den = map(int, n.split("/"))
    return (x_num * n_num) % (x_den * n_den) == 0


def get_row(lst, x):
    coordinates = []
    for row_index, row in enumerate(lst):
        for column_index in range(len(row) - 1, -1, -1):
            if row[column_index] == x:
                coordinates.append((row_index, column_index))
    return coordinates


def total_match(lst1, lst2):
    if sum(len(string) for string in lst1) <= sum(len(string) for string in lst2):
        return lst1
    return lst2


def is_simple_power(x, n):
    if x == 1:
        return True
    if n == 0:
        return x == 0
    if n == 1:
        return False
    if n == -1:
        return x == -1
    if x == 0:
        return False
    while x % n == 0:
        x //= n
    return x == 1


def bf(planet1, planet2):
    planets = ["Mercury", "Venus", "Earth", "Mars",
               "Jupiter", "Saturn", "Uranus", "Neptune"]
    if planet1 not in planets or planet2 not in planets:
        return ()
    first = planets.index(planet1)
    second = planets.index(planet2)
    if first > second:
        first, second = second, first
    return tuple(planets[first + 1:second])


def odd_count(lst):
    result = []
    for string in lst:
        count = sum(int(digit) % 2 for digit in string)
        result.append("the number of odd elements " + str(count)
                      + "n the str" + str(count) + "ng " + str(count)
                      + " of the " + str(count) + "nput.")
    return result


def compare(game, guess):
    return [abs(score - prediction) for score, prediction in zip(game, guess)]


def by_length(arr):
    names = ["One", "Two", "Three", "Four", "Five",
             "Six", "Seven", "Eight", "Nine"]
    digits = sorted((value for value in arr if 1 <= value <= 9), reverse=True)
    return [names[value - 1] for value in digits]


def multiply(a, b):
    return (abs(a) % 10) * (abs(b) % 10)


def intersection(interval1, interval2):
    start = max(interval1[0], interval2[0])
    end = min(interval1[1], interval2[1])
    length = end - start
    if length < 2:
        return "NO"
    for divisor in range(2, int(length ** 0.5) + 1):
        if length % divisor == 0:
            return "NO"
    return "YES"


def any_int(x, y, z):
    if not all(isinstance(value, int) for value in (x, y, z)):
        return False
    return x == y + z or y == x + z or z == x + y


def maximum(arr, k):
    return sorted(sorted(arr, reverse=True)[:k])
