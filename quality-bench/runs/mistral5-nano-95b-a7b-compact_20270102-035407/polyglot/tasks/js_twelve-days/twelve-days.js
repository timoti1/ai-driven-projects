export const recite = (start = 1, end = 12) => {
  const days = ['first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth','eleventh','twelfth'];
  const gifts = ['a Partridge in a Pear Tree','two Turtle Doves','three French Hens','four Calling Birds','five Gold Rings','six Geese-a-Laying','seven Swans-a-Swimming','eight Maids-a-Milking','nine Ladies Dancing','ten Lords-a-Leaping','eleven Pipers Piping','twelve Drummers Drumming'];
  if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end > 12 || start > end) throw new Error('invalid verse range');
  const verses = [];
  for (let day = start; day <= end; day++) {
    const index = day - 1;
    const selected = gifts.slice(0, index + 1).reverse();
    let list;
    if (selected.length === 1) list = selected[0];
    else list = selected.slice(0, -1).join(', ') + ', and ' + selected[selected.length - 1];
    verses.push(`On the ${days[index]} day of Christmas my true love gave to me: ${list}.`);
  }
  return verses.join('\n\n');
};
