export const clean = (number) => {
  const cleaned = String(number).trim();
  if (/[a-zA-Z]/.test(cleaned)) {
    throw new Error("letters not permitted");
  }
  if (/[^\d+()\-. ]/.test(cleaned)) {
    throw new Error("punctuations not permitted");
  }
  let digits = cleaned.replace(/[()\-. ]/g, "");
  if (digits.startsWith("+")) digits = digits.slice(1);
  if (digits.length < 10) throw new Error("must not be fewer than 10 digits");
  if (digits.length > 11) throw new Error("must not be greater than 11 digits");
  if (digits.length === 11) {
    if (digits[0] !== "1") throw new Error("11 digits must start with 1");
    digits = digits.slice(1);
  }
  if ("01".includes(digits[0])) {
    throw new Error(digits[0] === "1" ? "area code cannot start with one"
      : "area code cannot start with zero");
  }
  if ("01".includes(digits[3])) {
    throw new Error(digits[3] === "1" ? "exchange code cannot start with one"
      : "exchange code cannot start with zero");
  }
  return digits;
};