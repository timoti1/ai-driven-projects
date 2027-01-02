export const encode = (number) => {
  if (!Number.isInteger(number) || number < 0 || number > 0xFFFFFFFF) {
    throw new Error('Value must be a 32-bit unsigned integer');
  }
  if (number === 0) return [0];
  const groups = [];
  let remaining = number;
  while (remaining > 0) {
    groups.push(remaining % 128);
    remaining = Math.floor(remaining / 128);
  }
  groups.reverse();
  return groups.map((group, index) => index === groups.length - 1 ? group : group | 0x80);
};

export const decode = (bytes) => {
  let values = bytes;
  if (typeof bytes === 'string') values = bytes.trim().split(/\s+/).map(value => parseInt(value, 16));
  if (!Array.isArray(values) || values.length === 0 || values.some(value => !Number.isInteger(value) || value < 0 || value > 255)) {
    throw new Error('Invalid variable-length quantity');
  }
  let value = 0;
  for (let index = 0; index < values.length; index++) {
    const byte = values[index];
    const last = index === values.length - 1;
    if ((!last && (byte & 0x80) === 0) || (last && (byte & 0x80) !== 0)) {
      throw new Error('Invalid continuation bits');
    }
    value = value * 128 + (byte & 0x7F);
    if (value > 0xFFFFFFFF) throw new Error('Value exceeds 32 bits');
  }
  return value;
};
