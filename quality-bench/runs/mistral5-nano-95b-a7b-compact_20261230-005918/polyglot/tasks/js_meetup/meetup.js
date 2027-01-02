const weekdays = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

export const meetup = (weekOrOptions, weekday, month, year) => {
  let week = weekOrOptions;
  if (typeof weekOrOptions === 'object') {
    week = weekOrOptions.week;
    weekday = weekOrOptions.weekday ?? weekOrOptions.day;
    month = weekOrOptions.month;
    year = weekOrOptions.year;
  }
  const daysInMonth = new Date(year, Number(month) || months.indexOf(month) + 1, 0).getDate();
  const monthIndex = typeof month === 'number' ? month - 1 : months.indexOf(month);
  const weekdayIndex = typeof weekday === 'number' ? weekday : weekdays.indexOf(weekday);
  if (monthIndex < 0 || weekdayIndex < 0 || !['first', 'second', 'third', 'fourth', 'last', 'teenth'].includes(week)) {
    throw new Error('Invalid meetup arguments');
  }
  let day;
  if (week === 'teenth') {
    day = 13 + ((weekdayIndex - new Date(year, monthIndex, 13).getDay() + 7) % 7);
  } else if (week === 'last') {
    day = daysInMonth - ((new Date(year, monthIndex, daysInMonth).getDay() - weekdayIndex + 7) % 7);
  } else {
    const occurrence = { first: 1, second: 2, third: 3, fourth: 4 }[week];
    const firstDay = 1 + ((weekdayIndex - new Date(year, monthIndex, 1).getDay() + 7) % 7);
    day = firstDay + 7 * (occurrence - 1);
    if (day > daysInMonth) throw new Error('No such meetup in this month');
  }
  return new Date(year, monthIndex, day);
};
