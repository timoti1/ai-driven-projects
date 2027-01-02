class LedgerEntry {
  constructor() {
    this.date = undefined;
    this.description = undefined;
    this.change = undefined;
  }
}

export function createEntry(date, description, change) {
  const entry = new LedgerEntry();
  entry.date = new Date(date);
  entry.description = description;
  entry.change = change;
  return entry;
}

export function formatEntries(currency, locale, entries) {
  if (!['en-US', 'nl-NL'].includes(locale) || !['USD', 'EUR'].includes(currency)) throw new Error('invalid locale or currency');
  const dutch = locale === 'nl-NL';
  const header = dutch
    ? 'Datum'.padEnd(10, ' ') + ' | ' + 'Omschrijving'.padEnd(25, ' ') + ' | ' + 'Verandering'.padEnd(13, ' ')
    : 'Date'.padEnd(10, ' ') + ' | ' + 'Description'.padEnd(25, ' ') + ' | ' + 'Change'.padEnd(13, ' ');
  const sorted = entries.slice().sort((a, b) => a.date - b.date || a.change - b.change || a.description.localeCompare(b.description));
  const lines = [header];
  for (const entry of sorted) {
    const day = String(entry.date.getDate()).padStart(2, '0');
    const month = String(entry.date.getMonth() + 1).padStart(2, '0');
    const year = entry.date.getFullYear();
    const date = dutch ? `${day}-${month}-${year}` : `${month}/${day}/${year}`;
    const description = entry.description.length > 25 ? entry.description.substring(0, 22) + '...' : entry.description.padEnd(25, ' ');
    const options = {
      style: 'currency', currency,
      minimumFractionDigits: 2, maximumFractionDigits: 2,
    };
    if (dutch) options.currencyDisplay = 'narrowSymbol';
    let change;
    if (!dutch && entry.change < 0) {
      change = `(${Math.abs(entry.change / 100).toLocaleString(locale, options)})`;
    } else {
      change = `${(entry.change / 100).toLocaleString(locale, options)} `;
    }
    lines.push(`${date} | ${description} | ${change.padStart(13, ' ')}`);
  }
  return lines.join('\n');
}
