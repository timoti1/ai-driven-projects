const OPS = {
  plus: "+",
  minus: "-",
  multiplied: "*",
  divided: "/",
};

export const answer = (question) => {
  const q = String(question).trim();
  if (!q.startsWith("What is ") || !q.endsWith("?")) {
    throw new Error("unknown question");
  }
  const body = q.slice("What is ".length, -1).trim();
  if (!body) throw new Error("unknown question");

  const tokens = body.split(/\s+/);
  const isNumber = (t) => /^-?\d+$/.test(t);

  if (!isNumber(tokens[0])) throw new Error("unknown question");

  let result = parseInt(tokens[0], 10);
  let i = 1;
  while (i < tokens.length) {
    const op = tokens[i];
    if (!(op in OPS)) {
      if (op === "by") throw new Error("unknown operation");
      throw new Error("unknown operation");
    }
    if (op === "multiplied" || op === "divided") {
      if (tokens[i + 1] !== "by") throw new Error("unknown operation");
      i += 1;
    }
    if (i + 1 >= tokens.length || !isNumber(tokens[i + 1])) {
      throw new Error("unknown question");
    }
    const value = parseInt(tokens[i + 1], 10);
    switch (OPS[op]) {
      case "+":
        result += value;
        break;
      case "-":
        result -= value;
        break;
      case "*":
        result *= value;
        break;
      case "/":
        if (value === 0) throw new Error("divide by zero");
        result /= value;
        break;
    }
    i += 2;
  }
  if (!Number.isInteger(result)) throw new Error("unknown question");
  return result;
};