export const tournamentTally = (input) => {
  const header = 'Team                           | MP |  W |  D |  L |  P';
  const table = {};

  const ensure = (name) => {
    if (!table[name]) table[name] = { MP: 0, W: 0, D: 0, L: 0 };
    return table[name];
  };

  const lines = String(input)
    .split('\n')
    .map((line) => line.trim())
    .filter((line) => line !== '');

  for (const line of lines) {
    const parts = line.split(',');
    const left = parts[0].trim().split(' ');
    const right = parts[1].trim().split(' ');
    const nameA = left.slice(0, -1).join(' ');
    const scoreA = Number(left[left.length - 1]);
    const nameB = right.slice(0, -1).join(' ');
    const scoreB = Number(right[right.length - 1]);
    const teamA = ensure(nameA);
    const teamB = ensure(nameB);
    teamA.MP += 1;
    teamB.MP += 1;
    if (scoreA > scoreB) {
      teamA.W += 1;
      teamB.L += 1;
    } else if (scoreA < scoreB) {
      teamA.L += 1;
      teamB.W += 1;
    } else {
      teamA.D += 1;
      teamB.D += 1;
    }
  }

  const rows = Object.entries(table)
    .map(([name, stats]) => ({ name, ...stats, P: stats.W * 3 + stats.D }))
    .sort((a, b) => {
      if (b.P !== a.P) return b.P - a.P;
      return a.name.toLowerCase() < b.name.toLowerCase() ? -1 : 1;
    });

  const formatRow = (row) => {
    const pad = (value) => String(value).padStart(2);
    return `${row.name.padEnd(31)}| ${pad(row.MP)} | ${pad(row.W)} | ${pad(row.D)} | ${pad(row.L)} | ${pad(row.P)}`;
  };

  return [header, ...rows.map(formatRow)].join('\n');
};
