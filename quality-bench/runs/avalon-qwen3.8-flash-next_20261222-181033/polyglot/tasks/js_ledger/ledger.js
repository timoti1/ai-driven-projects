const LOCALES = {
  'en-US': {
    headers: ['Date', 'Description', 'Change'],
    formatDate: (date) =>
      `${String(date.getMonth() + 1).padStart(2, '0')}/` +
      `${String(date.getDate()).padStart(2, '0')}/` +
      `${date.getFullYear()}`,
    negativeFormat: 'parentheses',
    currencyDisplay: undefined,
  },
  'nl-NL': {
    headers: ['Datum', 'Omschrijving', 'Verandering'],
    formatDate: (date) =>
      `${String(date.getDate()).padStart(2, '0')}-` +
      `${String(date.getMonth() + 1).padStart(2, '0')}-` +
      `${date.getFullYear()}`,
    negativeFormat: 'plain',
    currencyDisplay: 'narrowSymbol',
  },
};

const DESCRIPTION_WIDTH = 25;
const CHANGE_WIDTH = 13;
const DATE_WIDTH = 10;

function formatChange(change, currency, locale) {
  const settings = LOCALES[locale];
  const options = {
    style: 'currency',
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  };
  if (settings.currencyDisplay) options.currencyDisplay = settings.currencyDisplay;

  const amount = change / 100;
  if (settings.negativeFormat === 'parentheses' && change < 0) {
    const absolute = Math.abs(amount).toLocaleString(locale, options);
    return `(${absolute})`;
  }
  return `${amount.toLocaleString(locale, options)} `;
}

function formatDescription(description) {
  if (description.length > DESCRIPTION_WIDTH) {
    return `${description.substring(0, DESCRIPTION_WIDTH - 3)}...`;
  }
  return description.padEnd(DESCRIPTION_WIDTH, ' ');
}

function compare(left, right) {
  return (
    left.date - right.date ||
    left.change - right.change ||
    left.description.localeCompare(right.description)
  );
}

export function createEntry(date, description, change) {
  return { date: new Date(date), description, change };
}

export function formatEntries(currency, locale, entries) {
  const { headers, formatDate } = LOCALES[locale];
  const header =
    headers[0].padEnd(DATE_WIDTH, ' ') +
    ' | ' +
    headers[1].padEnd(DESCRIPTION_WIDTH, ' ') +
    ' | ' +
    headers[2].padEnd(CHANGE_WIDTH, ' ');

  const rows = entries
    .slice()
    .sort(compare)
    .map(
      (entry) =>
        `${formatDate(entry.date).padEnd(DATE_WIDTH, ' ')} | ` +
        `${formatDescription(entry.description)} | ` +
        `${formatChange(entry.change, currency, locale).padStart(CHANGE_WIDTH, ' ')}`,
    );

  return [header, ...rows].join('\n');
}
