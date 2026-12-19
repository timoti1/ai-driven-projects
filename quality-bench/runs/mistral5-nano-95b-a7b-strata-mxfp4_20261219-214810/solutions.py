def reverse_delete(s, c):
    for ch in c:
        s = s.replace(ch, "")
    return s, s == s[::-1]


def filter_by_prefix(strings, prefix):
    return [string for string in strings if string.startswith(prefix)]


def separate_paren_groups(paren_string):
    result = []
    current = []
    depth = 0
    for char in paren_string:
        if char == ' ':
            continue
        current.append(char)
        if char == '(':
            depth += 1
        elif char == ')':
            depth -= 1
            if depth == 0:
                result.append(''.join(current))
                current = []
    return result


def strlen(string):
    return len(string)


def sorted_list_sum(lst):
    return sorted((word for word in lst if len(word) % 2 == 0), key=lambda word: (len(word), word))


def sum_product(numbers):
    product = 1
    for number in numbers:
        product *= number
    return sum(numbers), product


def rescale_to_unit(numbers):
    minimum = min(numbers)
    maximum = max(numbers)
    if minimum == maximum:
        return [0.0 for _ in numbers]
    scale = maximum - minimum
    return [(number - minimum) / scale for number in numbers]


def factorize(n):
    factors = []
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors.append(divisor)
            n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors.append(n)
    return factors


def next_smallest(lst):
    unique = sorted(set(lst))
    return unique[1] if len(unique) > 1 else None


def sum_to_n(n):
    return n * (n + 1) // 2


def mean_absolute_deviation(numbers):
    mean = sum(numbers) / len(numbers)
    return sum(abs(number - mean) for number in numbers) / len(numbers)


def filter_by_substring(strings, substring):
    return [string for string in strings if substring in string]


def Strongest_Extension(class_name, extensions):
    strongest = extensions[0]
    strongest_value = sum(char.isupper() for char in strongest) - sum(char.islower() for char in strongest)
    for extension in extensions[1:]:
        value = sum(char.isupper() for char in extension) - sum(char.islower() for char in extension)
        if value > strongest_value:
            strongest = extension
            strongest_value = value
    return class_name + '.' + strongest


def sort_array(array):
    if not array:
        return []
    reverse = (array[0] + array[-1]) % 2 == 0
    return sorted(array, reverse=reverse)


def get_odd_collatz(n):
    odd_numbers = set()
    while True:
        if n % 2 == 1:
            odd_numbers.add(n)
        if n == 1:
            break
        n = n // 2 if n % 2 == 0 else 3 * n + 1
    return sorted(odd_numbers)


def get_closest_vowel(word):
    vowels = 'aeiouAEIOU'
    for index in range(len(word) - 2, 0, -1):
        if (word[index] in vowels and word[index - 1] not in vowels
                and word[index + 1] not in vowels):
            return word[index]
    return ''


def encode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[1:] + group[0]) if len(group) == 3 else group for group in groups]
    return ''.join(groups)


def decode_cyclic(s):
    groups = [s[(3 * i):min((3 * i + 3), len(s))] for i in range((len(s) + 2) // 3)]
    groups = [(group[-1] + group[:-1]) if len(group) == 3 else group for group in groups]
    return ''.join(groups)


def do_algebra(operator, operand):
    expression = str(operand[0])
    for op, number in zip(operator, operand[1:]):
        expression += op + str(number)
    return eval(expression)


def fib4(n):
    values = [0, 0, 2, 0]
    if n < len(values):
        return values[n]
    for _ in range(4, n + 1):
        values.append(sum(values[-4:]))
    return values[n]


def string_to_md5(text):
    if not text:
        return None
    import hashlib
    return hashlib.md5(text.encode()).hexdigest()


def below_zero(operations):
    balance = 0
    for operation in operations:
        balance += operation
        if balance < 0:
            return True
    return False


def prod_signs(arr):
    if not arr:
        return None
    if 0 in arr:
        return 0
    sign = 1
    for number in arr:
        if number < 0:
            sign = -sign
    return sign * sum(abs(number) for number in arr)


def valid_date(date):
    parts = date.split('-')
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        return False
    month, day, year = parts
    if len(month) != 2 or len(day) != 2 or len(year) != 4:
        return False
    month_number = int(month)
    day_number = int(day)
    if not 1 <= month_number <= 12 or day_number < 1:
        return False
    if month_number in (1, 3, 5, 7, 8, 10, 12):
        return day_number <= 31
    if month_number in (4, 6, 9, 11):
        return day_number <= 30
    return day_number <= 29


def fibfib(n):
    values = [0, 0, 1]
    if n < len(values):
        return values[n]
    for _ in range(3, n + 1):
        values.append(sum(values[-3:]))
    return values[n]


def count_distinct_characters(string):
    return len(set(string.lower()))


def is_equal_to_sum_even(n):
    return n >= 8 and n % 2 == 0


def match_parens(lst):
    def is_good(text):
        balance = 0
        for char in text:
            balance += 1 if char == '(' else -1
            if balance < 0:
                return False
        return balance == 0
    return 'Yes' if is_good(lst[0] + lst[1]) or is_good(lst[1] + lst[0]) else 'No'


def parse_music(music_string):
    beats = {'o': 4, 'o|': 2, '.|': 1}
    return [beats[note] for note in music_string.split()]


def filter_integers(values):
    return [value for value in values if type(value) is int]


def digits(n):
    product = 1
    found_odd = False
    for char in str(n):
        digit = int(char)
        if digit % 2 == 1:
            product *= digit
            found_odd = True
    return product if found_odd else 0
