def append(list1, list2):
    out = list(list1)
    for item in list2:
        out.append(item)
    return out


def concat(lists):
    out = []
    for lst in lists:
        for item in lst:
            out.append(item)
    return out


def filter(function, lst):
    return [item for item in lst if function(item)]


def length(lst):
    n = 0
    for _ in lst:
        n += 1
    return n


def map(function, lst):
    return [function(item) for item in lst]


def foldl(function, lst, initial):
    acc = initial
    for item in lst:
        acc = function(acc, item)
    return acc


def foldr(function, lst, initial):
    acc = initial
    items = list(lst)
    for i in range(len(items) - 1, -1, -1):
        acc = function(items[i], acc)
    return acc


def reverse(lst):
    return list(lst)[::-1]