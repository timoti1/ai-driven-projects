const PATTERNS = {
  0: [" _ ", "| |", "|_|"],
  1: ["   ", "  |", "  |"],
  2: [" _ ", " _|", "|_ "],
  3: [" _ ", " _|", " _|"],
  4: ["   ", "|_|", "  |"],
  5: [" _ ", "|_ ", " _|"],
  6: [" _ ", "|_ ", "|_|"],
  7: [" _ ", "  |", "  |"],
  8: [" _ ", "|_|", "|_|"],
  9: [" _ ", "|_|", " _|"],
};

const attempt = (rows, w, o) => {
  const maxLen = Math.max(...rows.map((r) => r.length));
  const n = Math.floor((maxLen - o) / w);
  if (n < 1) return null;
  const digits = [];
  for (let k = 0; k < n; k++) {
    const s = o + k * w;
    const chunk = rows.map((r) => r.slice(s, s + 3).padEnd(3, " "));
    const matches = Object.entries(PATTERNS).filter(
      ([, p]) => p[0] === chunk[0] && p[1] === chunk[1] && p[2] === chunk[2]
    );
    if (matches.length !== 1) return null;
    digits.push(matches[0][0]);
  }
  return digits.join("");
};

export const convert = (input) => {
  const lines = String(input).split("\n");
  const records = [];
  let current = [];
  for (const line of lines) {
    if (line.trim() === "") {
      if (current.length) {
        records.push(current);
        current = [];
      }
    } else {
      current.push(line);
    }
  }
  if (current.length) records.push(current);

  if (records.length === 0) return "";

  const out = [];
  for (const record of records) {
    if (record.length !== 3) {
      throw new Error("invalid size");
    }
    const maxLen = Math.max(...record.map((r) => r.length));
    let result = null;
    for (const [w, o] of [[3, 0], [3, 1], [3, 2], [3, 3], [4, 0], [4, 1]]) {
      result = attempt(record, w, o);
      if (result !== null) break;
    }
    if (result === null) {
      result = "?";
    }
    out.push(result);
  }
  return out.join(",");
};