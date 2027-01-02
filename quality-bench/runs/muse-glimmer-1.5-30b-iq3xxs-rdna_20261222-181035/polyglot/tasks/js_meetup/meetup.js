
export const meetup = (...args) => {
  let month, day, year, week;
  if(args.length===2 && typeof args[0]==='object'){ month=args[0].month; day=args[0].day; year=args[0].year; week=args[1]; }
  else if(args.length===4){ week=args[0]; day=args[1]; month=args[2]; year=args[3]; }
  else if(args.length===2 && typeof args[0]==='string'){ week=args[0]; day=args[1]; }
  else { throw new Error('bad args'); }
  const monthIndex={January:0,February:1,March:2,April:3,May:4,June:5,July:6,August:7,September:8,October:9,November:10,December:11}[month];
  const weekday={Sunday:0,Monday:1,Tuesday:2,Wednesday:3,Thursday:4,Friday:5,Saturday:6}[day];
  const daysInMonth=new Date(year, monthIndex+1, 0).getDate();
  if(week==='teenth'){
    for(let d=13; d<=19; d++) if(new Date(year, monthIndex, d).getDay()===weekday) return new Date(year, monthIndex, d);
  } else if(week==='last'){
    for(let d=daysInMonth; d>=1; d--) if(new Date(year, monthIndex, d).getDay()===weekday) return new Date(year, monthIndex, d);
  } else {
    const n={first:1,second:2,third:3,fourth:4,fifth:5}[week];
    let count=0;
    for(let d=1; d<=daysInMonth; d++) if(new Date(year, monthIndex, d).getDay()===weekday){ count++; if(count===n) return new Date(year, monthIndex, d); }
  }
  throw new Error('not found');
};
