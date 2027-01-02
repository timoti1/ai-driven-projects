def encode(numbers):
    result = []
    for number in numbers:
        bytes_ = [number & 0x7F]
        remaining = number >> 7
        while remaining > 0:
            bytes_.insert(0, (remaining & 0x7F) | 0x80)
            remaining >>= 7
        result.extend(bytes_)
    return result


def decode(bytes_):
    numbers = []
    value = 0
    started = False
    for byte in bytes_:
        if byte & 0x80:
            value = (value << 7) | (byte & 0x7F)
            started = True
        else:
            numbers.append((value << 7) | byte)
            value = 0
            started = False
    if started:
        raise ValueError("incomplete sequence")
    return numbers
