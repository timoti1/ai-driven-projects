// Refactoring log: separated entry data, formatting, locale rules, and sorting.
class LedgerEntry {
  constructor(date, description, change) {
    this.date = date;
    this.description = description;
    this.change = change;
  }
}

export function createEntry(date, description, change) {
  return new LedgerEntry(new Date(date), description, change);
}

export function formatEntries(currency, locale, entries) {
  if (!['USD', 'EUR'].includes(currency) || !['en-US', 'nl-NL'].includes(locale)) {
    throw new Error('Unsupported currency or locale');
  }
  const dutch = locale === 'nl-NL';
  const header = dutch
    ? 'Datum'.padEnd(10) + ' | ' + 'Omschrijving'.padEnd(25) + ' | ' + 'Verandering'.padEnd(13)
    : 'Date'.padEnd(10) + ' | ' + 'Description'.padEnd(25) + ' | ' + 'Change'.padEnd(13);
  const sorted = [...entries].sort((a, b) =>
    a.date - b.date || a.change - b.change || a.description.localeCompare(b.description));
  const lines = sorted.map(entry => {
    const date = dutch
      ? `${String(entry.date.getDate()).padStart(2, '0')}-${String(entry.date.getMonth() + 1).padStart(2, '0')}-${entry.date.getFullYear()}`
      : `${String(entry.date.getMonth() + 1).padStart(2, '0')}/${String(entry.date.getDate()).padStart(2, '0')}/${entry.date.getFullYear()}`;
    const description = entry.description.length > 25
      ? entry.description.substring(0, 22) + '...'
      : entry.description.padEnd(25);
    const options = {
      style: 'currency', currency,
      ...(dutch ? { currencyDisplay: 'narrowSymbol' } : {}),
      minimumFractionDigits: 2, maximumFractionDigits: 2,
    };
    let change = (entry.change / 100).toLocaleString(locale, options);
    if (!dutch && entry.change < 0) change = `(${change.replace('-', '')})`;
    if (!dutch && entry.change >= 0) change += ' ';
    if (dutch && entry.change >= 0) change += ' ';
    return `${date} | ${description} | ${change.padStart(13)}`;
  });
  return [header, ...lines].join('\n');
}
