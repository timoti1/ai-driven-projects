def encode(numbers):
    result = []
    for number in numbers:
        if number < 0 or number > 0xFFFFFFFF:
            raise ValueError(f"number out of range: {number}")
        parts = [number & 0x7F]
        value = number >> 7
        while value > 0:
            parts.append((value & 0x7F) | 0x80)
            value >>= 7
        result.extend(reversed(parts))
    return result


def decode(bytes_):
    numbers = []
    current = 0
    shift = 0
    for byte in bytes_:
        current |= (byte & 0x7F) << shift
        shift += 7
        if byte & 0x80:
            continue
        numbers.append(current)
        current = 0
        shift = 0
    return numbers