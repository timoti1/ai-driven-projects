export const encode = (number) => {
  if (!Number.isInteger(number) || number < 0 || number > 0xFFFFFFFF) throw new Error('invalid integer');
  if (number === 0) return [0];
  const bytes = [];
  while (number > 0) { bytes.unshift(number & 0x7F); number = Math.floor(number / 128); }
  for (let i = 0; i < bytes.length - 1; i++) bytes[i] |= 0x80;
  return bytes;
};

export const decode = (bytes) => {
  if (!Array.isArray(bytes) || !bytes.length) throw new Error('invalid VLQ');
  let value = 0;
  for (const byte of bytes) {
    if (!Number.isInteger(byte) || byte < 0 || byte > 255) throw new Error('invalid VLQ');
    value = value * 128 + (byte & 0x7F);
  }
  return value;
};
