const POINTS = { win: 3, draw: 1, loss: 0 };

export const tournamentTally = (input) => {
  const lines = Array.isArray(input) ? input : String(input).split("\n");
  const stats = new Map();

  const get = (name) => {
    if (!stats.has(name)) {
      stats.set(name, { name, mp: 0, w: 0, d: 0, l: 0, p: 0 });
    }
    return stats.get(name);
  };

  for (const line of lines) {
    const trimmed = line.trim();
    if (!trimmed) continue;
    const [team1, team2, result] = trimmed.split(";").map((s) => s.trim());
    const t1 = get(team1);
    const t2 = get(team2);
    t1.mp++;
    t2.mp++;
    if (result === "win") {
      t1.w++;
      t1.p += POINTS.win;
      t2.l++;
    } else if (result === "loss") {
      t2.w++;
      t2.p += POINTS.win;
      t1.l++;
    } else {
      t1.d++;
      t2.d++;
      t1.p += POINTS.draw;
      t2.p += POINTS.draw;
    }
  }

  const rows = [...stats.values()].sort(
    (a, b) => b.p - a.p || a.name.localeCompare(b.name)
  );

  let output = "Team                           | MP |  W |  D |  L |  P";
  for (const r of rows) {
    output += `\n${r.name.padEnd(31)} | ${String(r.mp).padStart(2)} | ${String(r.w).padStart(2)} | ${String(r.d).padStart(2)} | ${String(r.l).padStart(2)} | ${String(r.p).padStart(2)}`;
  }
  return output;
};