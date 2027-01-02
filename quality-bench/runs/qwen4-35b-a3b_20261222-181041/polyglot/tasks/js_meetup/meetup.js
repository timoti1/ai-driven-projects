const WEEKDAYS = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"];

const normalizeWeekday = (w) => {
  const key = String(w).toLowerCase();
  const idx = WEEKDAYS.findIndex((d) => d === key || d.startsWith(key));
  if (idx === -1) throw new Error("invalid weekday");
  return idx;
};

export const meetup = (month, year, weekday, weekOf) => {
  const months = ["january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december"];
  const m = months.findIndex((d) => d === String(month).toLowerCase() || d.startsWith(String(month).toLowerCase().slice(0, 3)));
  const dayOfWeek = normalizeWeekday(weekday);

  const daysInMonth = new Date(year, m + 1, 0).getDate();
  const matches = [];
  for (let day = 1; day <= daysInMonth; day++) {
    const date = new Date(year, m, day);
    if (date.getDay() === dayOfWeek) matches.push(day);
  }

  let day;
  switch (String(weekOf).toLowerCase()) {
    case "first":
      day = matches[0];
      break;
    case "second":
      day = matches[1];
      break;
    case "third":
      day = matches[2];
      break;
    case "fourth":
      day = matches[3];
      break;
    case "last":
      day = matches[matches.length - 1];
      break;
    case "teenth":
      day = matches.find((d) => d >= 13 && d <= 19);
      break;
    default:
      throw new Error("invalid week of month");
  }

  return new Date(year, m, day);
};