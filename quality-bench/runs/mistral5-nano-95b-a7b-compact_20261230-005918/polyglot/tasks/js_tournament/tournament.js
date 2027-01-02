export const tournamentTally = (input) => {
  const teams = new Map();
  const getTeam = name => {
    if (!teams.has(name)) teams.set(name, { name, mp: 0, w: 0, d: 0, l: 0, p: 0 });
    return teams.get(name);
  };
  for (const line of String(input).split('\n')) {
    if (!line.trim()) continue;
    const parts = line.split(';');
    if (parts.length !== 3) throw new Error('Invalid match result');
    const [homeName, awayName, result] = parts;
    const home = getTeam(homeName);
    const away = getTeam(awayName);
    home.mp++; away.mp++;
    if (result === 'win') {
      home.w++; home.p += 3; away.l++;
    } else if (result === 'loss') {
      home.l++; away.w++; away.p += 3;
    } else if (result === 'draw') {
      home.d++; away.d++; home.p++; away.p++;
    } else throw new Error('Invalid match result');
  }
  const ranked = [...teams.values()].sort((a, b) => b.p - a.p || a.name.localeCompare(b.name));
  const lines = ['Team                           | MP |  W |  D |  L |  P'];
  for (const team of ranked) {
    lines.push(`${team.name.padEnd(31)}| ${String(team.mp).padStart(2)} | ${String(team.w).padStart(2)} | ${String(team.d).padStart(2)} | ${String(team.l).padStart(2)} | ${String(team.p).padStart(2)}`);
  }
  return lines.join('\n');
};
