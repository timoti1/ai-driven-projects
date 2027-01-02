const WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

const NTH = {
  '1st': 1,
  '2nd': 2,
  '3rd': 3,
  '4th': 4,
  '5th': 5,
  first: 1,
  second: 2,
  third: 3,
  fourth: 4,
  fifth: 5,
};

function meetup(year, month, schedule, weekday) {
  const weekdayIndex = WEEKDAYS.indexOf(weekday);
  if (weekdayIndex === -1) throw new Error(`Unknown weekday: ${weekday}`);

  if (schedule === 'teenth') {
    for (let day = 13; day <= 19; day += 1) {
      const date = new Date(year, month - 1, day);
      if (date.getDay() === weekdayIndex) return date;
    }
    throw new Error(`No teenth ${weekday} in ${month}/${year}`);
  }

  if (schedule === 'last') {
    const lastDay = new Date(year, month, 0).getDate();
    for (let day = lastDay; day > lastDay - 7; day -= 1) {
      const date = new Date(year, month - 1, day);
      if (date.getDay() === weekdayIndex) return date;
    }
    throw new Error(`No last ${weekday} in ${month}/${year}`);
  }

  const nth = NTH[schedule];
  if (nth !== undefined) {
    const firstWeekday = new Date(year, month - 1, 1).getDay();
    const offset = (weekdayIndex - firstWeekday + 7) % 7;
    const day = 1 + offset + (nth - 1) * 7;
    const date = new Date(year, month - 1, day);
    if (date.getMonth() !== month - 1) {
      throw new Error(`No ${schedule} ${weekday} in ${month}/${year}`);
    }
    return date;
  }

  throw new Error(`Unknown schedule: ${schedule}`);
}

export { meetup };
