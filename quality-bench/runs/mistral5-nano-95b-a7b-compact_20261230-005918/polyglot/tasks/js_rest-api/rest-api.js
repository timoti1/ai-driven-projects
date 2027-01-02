const copyUser = user => ({
  name: user.name,
  owes: { ...user.owes },
  owed_by: { ...user.owed_by },
  balance: Object.values(user.owed_by).reduce((sum, amount) => sum + amount, 0) -
    Object.values(user.owes).reduce((sum, amount) => sum + amount, 0),
});

export class RestAPI {
  constructor(database = {}) {
    this.database = database;
    this.records = new Map();
    let initial = [];
    if (database instanceof Map) initial = [...database.values()];
    else if (Array.isArray(database)) initial = database;
    else if (Array.isArray(database.users)) initial = database.users;
    else if (database.users && typeof database.users === 'object') initial = Object.values(database.users);
    else initial = Object.values(database).filter(value => value && typeof value === 'object');
    for (const user of initial) {
      if (!user || typeof user.name !== 'string') continue;
      this.records.set(user.name, {
        name: user.name,
        owes: { ...(user.owes || {}) },
        owed_by: { ...(user.owed_by || {}) },
      });
    }
    this.sync();
  }

  sync() {
    const users = [...this.records.values()].map(copyUser);
    if (Array.isArray(this.database)) {
      this.database.splice(0, this.database.length, ...users);
    } else if (Array.isArray(this.database.users)) {
      this.database.users.splice(0, this.database.users.length, ...users);
    } else if (this.database.users && typeof this.database.users === 'object') {
      for (const key of Object.keys(this.database.users)) delete this.database.users[key];
      for (const user of users) this.database.users[user.name] = user;
    } else if (this.database instanceof Map) {
      this.database.clear();
      for (const user of users) this.database.set(user.name, user);
    } else {
      for (const key of Object.keys(this.database)) delete this.database[key];
      for (const user of users) this.database[user.name] = user;
    }
  }

  get(url) {
    const parsed = new URL(url, 'http://localhost');
    if (parsed.pathname !== '/users') throw new Error('Not found');
    const requested = parsed.searchParams.get('users');
    let users = [...this.records.values()];
    if (requested !== null) {
      const names = requested.split(',').filter(Boolean);
      users = names.map(name => {
        const user = this.records.get(name);
        if (!user) throw new Error(`User ${name} does not exist`);
        return user;
      });
    }
    users.sort((a, b) => a.name.localeCompare(b.name));
    return { users: users.map(copyUser) };
  }

  post(url, payload) {
    const data = typeof payload === 'string' ? JSON.parse(payload) : payload;
    if (!data || typeof data !== 'object') throw new Error('Invalid payload');
    if (url === '/add') {
      const name = data.user;
      if (typeof name !== 'string' || !name) throw new Error('Invalid user name');
      if (this.records.has(name)) throw new Error(`User ${name} already exists`);
      this.records.set(name, { name, owes: {}, owed_by: {} });
      this.sync();
      return copyUser(this.records.get(name));
    }
    if (url === '/iou') {
      const { lender, borrower, amount } = data;
      if (!this.records.has(lender) || !this.records.has(borrower)) throw new Error('Unknown user');
      if (lender === borrower) throw new Error('Lender and borrower must be different');
      if (typeof amount !== 'number' || !Number.isFinite(amount) || amount <= 0) {
        throw new Error('Invalid IOU amount');
      }
      const lenderUser = this.records.get(lender);
      const borrowerUser = this.records.get(borrower);
      lenderUser.owed_by[borrower] = (lenderUser.owed_by[borrower] || 0) + amount;
      borrowerUser.owes[lender] = (borrowerUser.owes[lender] || 0) + amount;
      this.sync();
      return { users: [lenderUser, borrowerUser]
        .sort((a, b) => a.name.localeCompare(b.name)).map(copyUser) };
    }
    throw new Error('Not found');
  }
}
