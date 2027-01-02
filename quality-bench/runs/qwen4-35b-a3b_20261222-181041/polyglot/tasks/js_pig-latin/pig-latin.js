const VOWELS = new Set(["a", "e", "i", "o", "u"]);

const pig = (w) => {
  for (let i = 0; i < w.length; i++) {
    if (w[i] === "q" && i + 1 < w.length && w[i + 1] === "u") {
      let allConsonants = true;
      for (let j = 0; j < i; j++) {
        if (VOWELS.has(w[j]) || w[j] === "y") {
          allConsonants = false;
          break;
        }
      }
      if (allConsonants) {
        return w.slice(i + 2) + w.slice(0, i + 2) + "ay";
      }
      break;
    }
  }
  for (let i = 0; i < w.length; i++) {
    if (VOWELS.has(w[i])) {
      return w.slice(i) + w.slice(0, i) + "ay";
    }
    if (w[i] === "y" && i > 0) {
      return w.slice(i + 1) + w.slice(0, i + 1) + "ay";
    }
  }
  return w + "ay";
};

export const translate = (text) => {
  return String(text)
    .split(/\s+/)
    .filter((w) => w !== "")
    .map((w) => pig(w.toLowerCase()))
    .join(" ");
};