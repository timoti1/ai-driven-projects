export const encode = (n) => {
  if (!Number.isInteger(n) || n < 0 || n > 0xffffffff) {
    throw new Error("out of range");
  }
  const groups = [];
  let v = n;
  do {
    groups.push(v & 0x7f);
    v = Math.floor(v / 128);
  } while (v > 0);
  const reversed = groups.reverse();
  const bytes = reversed.map((g, i) => (i < reversed.length - 1 ? g | 0x80 : g));
  return bytes.map((b) => b.toString(16).toUpperCase().padStart(2, "0")).join(" ");
};

export const decode = (input) => {
  const bytes = String(input).trim().split(/\s+/).map((h) => parseInt(h, 16));
  if (bytes.some((b) => Number.isNaN(b))) throw new Error("invalid input");
  if (bytes.length === 0) throw new Error("invalid input");
  for (let i = 0; i < bytes.length - 1; i++) {
    if (!(bytes[i] & 0x80)) throw new Error("invalid input");
  }
  let value = 0;
  for (const b of bytes) {
    value = value * 128 + (b & 0x7f);
  }
  return value;
};