export const encode = (numbers) => {
  const result = [];
  for (const number of numbers) {
    const bytes = [number & 0x7f];
    let remaining = number >>> 7;
    while (remaining > 0) {
      bytes.unshift((remaining & 0x7f) | 0x80);
      remaining >>>= 7;
    }
    result.push(...bytes);
  }
  return result;
};

export const decode = (bytes) => {
  const numbers = [];
  let index = 0;
  while (index < bytes.length) {
    const group = [];
    while (index < bytes.length) {
      const byte = bytes[index];
      index += 1;
      group.push(byte);
      if ((byte & 0x80) === 0) break;
      if (group.length > 5) throw new Error('Invalid byte sequence');
    }
    if ((group[group.length - 1] & 0x80) !== 0) {
      throw new Error('Incomplete byte sequence');
    }
    if (group.length > 1 && group[0] === 0x00) {
      throw new Error('Invalid continuation byte');
    }
    let value = 0;
    for (const byte of group) {
      value = ((value << 7) | (byte & 0x7f)) >>> 0;
    }
    if (value > 0xffffffff) throw new Error('Invalid byte sequence');
    if (group.length === 5 && group[1] > 0x10) {
      throw new Error('Invalid byte sequence');
    }
    if (group.length > 5) throw new Error('Invalid byte sequence');
    numbers.push(value);
  }
  return numbers;
};
