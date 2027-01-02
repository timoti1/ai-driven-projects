export const meetup = (year, month, week, day) => {
  const weekdays = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  const weekday = weekdays.findIndex(name => name.toLowerCase() === String(day).toLowerCase());
  if (weekday < 0 || month < 1 || month > 12) throw new Error('invalid date');
  const first = new Date(year, month - 1, 1);
  const daysInMonth = new Date(year, month, 0).getDate();
  let date;
  if (week === 'teenth') {
    const thirteenth = new Date(year, month - 1, 13);
    date = 13 + ((weekday - thirteenth.getDay() + 7) % 7);
  } else if (week === 'last') {
    const last = new Date(year, month - 1, daysInMonth);
    date = daysInMonth - ((last.getDay() - weekday + 7) % 7);
  } else {
    const occurrence = { first: 1, second: 2, third: 3, fourth: 4 }[week];
    if (!occurrence) throw new Error('invalid week');
    date = 1 + ((weekday - first.getDay() + 7) % 7) + (occurrence - 1) * 7;
  }
  if (date > daysInMonth) throw new Error('date does not exist');
  return new Date(year, month - 1, date);
};
