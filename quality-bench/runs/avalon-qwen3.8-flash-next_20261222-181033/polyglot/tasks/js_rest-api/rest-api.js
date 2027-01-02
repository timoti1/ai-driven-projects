export class RestAPI {
  constructor(database) {
    this.database = database || { users: [] };
    for (const user of this.database.users) {
      user.owes = user.owes || {};
      user.owed_by = user.owed_by || {};
      if (user.balance === undefined) {
        user.balance =
          sum(Object.values(user.owed_by)) - sum(Object.values(user.owes));
      }
    }
  }

  find(name) {
    return this.database.users.find((user) => user.name === name);
  }

  view(user) {
    const owes = {};
    const owedBy = {};
    for (const [name, amount] of Object.entries(user.owes || {})) {
      if (amount) owes[name] = amount;
    }
    for (const [name, amount] of Object.entries(user.owed_by || {})) {
      if (amount) owedBy[name] = amount;
    }
    return {
      name: user.name,
      owes,
      owed_by: owedBy,
      balance: sum(Object.values(owedBy)) - sum(Object.values(owes)),
    };
  }

  get(url) {
    const [path, query] = url.split('?');
    if (path !== '/users') throw new Error(`Unknown url: ${url}`);
    let users = this.database.users;
    if (query) {
      const params = new URLSearchParams(query);
      const names = params.get('users') ? params.get('users').split(',') : null;
      if (names) users = users.filter((user) => names.includes(user.name));
    }
    const sorted = users.slice().sort((a, b) => (a.name < b.name ? -1 : 1));
    return JSON.stringify({ users: sorted.map((user) => this.view(user)) });
  }

  post(url, payload) {
    const data = JSON.parse(payload);
    if (url === '/add') {
      const user = { name: data.user, owes: {}, owed_by: {}, balance: 0 };
      this.database.users.push(user);
      return JSON.stringify(this.view(user));
    }
    if (url === '/iou') {
      const lender = this.find(data.lender);
      const borrower = this.find(data.borrower);
      const amount = data.amount;
      const existing =
        (lender.owed_by[borrower.name] || 0) - (lender.owes[borrower.name] || 0);
      const net = existing + amount;
      if (net > 0) {
        lender.owed_by[borrower.name] = net;
        delete lender.owes[borrower.name];
        borrower.owes[lender.name] = net;
        delete borrower.owed_by[lender.name];
      } else if (net === 0) {
        delete lender.owed_by[borrower.name];
        delete lender.owes[borrower.name];
        delete borrower.owed_by[lender.name];
        delete borrower.owes[lender.name];
      } else {
        lender.owes[borrower.name] = -net;
        delete lender.owed_by[borrower.name];
        borrower.owed_by[lender.name] = -net;
        delete borrower.owes[lender.name];
      }
      const updated = [this.view(lender), this.view(borrower)].sort((a, b) =>
        a.name < b.name ? -1 : 1,
      );
      return JSON.stringify({ users: updated });
    }
    throw new Error(`Unknown url: ${url}`);
  }
}

function sum(values) {
  return values.reduce((total, value) => total + value, 0);
}
