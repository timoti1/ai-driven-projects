export const tournamentTally = (input) => {
  const teams = new Map();
  const get = name => {
    if (!teams.has(name)) teams.set(name, { name, mp: 0, w: 0, d: 0, l: 0, p: 0 });
    return teams.get(name);
  };
  for (const line of input.split('\n')) {
    if (!line.trim()) continue;
    const [first, second, result] = line.split(';');
    const a = get(first), b = get(second);
    a.mp++; b.mp++;
    if (result === 'draw') { a.d++; b.d++; a.p++; b.p++; }
    else if (result === 'win') { a.w++; a.p += 3; b.l++; }
    else if (result === 'loss') { b.w++; b.p += 3; a.l++; }
    else throw new Error('invalid result');
  }
  const ordered = [...teams.values()].sort((a, b) => b.p - a.p || a.name.localeCompare(b.name));
  const lines = ['Team                           | MP |  W |  D |  L |  P'];
  for (const team of ordered) lines.push(`${team.name.padEnd(30)} | ${String(team.mp).padStart(2)} | ${String(team.w).padStart(2)} | ${String(team.d).padStart(2)} | ${String(team.l).padStart(2)} | ${String(team.p).padStart(2)}`);
  return lines.join('\n');
};
