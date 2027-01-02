export class RestAPI {
  constructor(database = {}) {
    this.database = database;
    this.users = {};
    let initial = database.users ?? database;
    if (Array.isArray(initial)) {
      for (const user of initial) this.users[user.name] = { ...user, owes: { ...(user.owes || {}) }, owed_by: { ...(user.owed_by || {}) } };
    } else {
      for (const [name, user] of Object.entries(initial)) this.users[name] = { name, owes: { ...(user.owes || {}) }, owed_by: { ...(user.owed_by || {}) } };
    }
  }

  publicUser(name) {
    const user = this.users[name];
    if (!user) throw new Error(`unknown user: ${name}`);
    const balance = Object.values(user.owed_by).reduce((a, b) => a + b, 0) - Object.values(user.owes).reduce((a, b) => a + b, 0);
    return { name, owes: { ...user.owes }, owed_by: { ...user.owed_by }, balance };
  }

  get(url) {
    const [path, query = ''] = url.split('?');
    if (path !== '/users') throw new Error('unknown URL');
    let names = Object.keys(this.users);
    if (query) {
      const params = new URLSearchParams(query);
      if (params.has('users')) names = params.get('users').split(',').filter(Boolean);
    }
    return { users: names.sort().map(name => this.publicUser(name)) };
  }

  post(url, payload) {
    if (url === '/add') {
      const name = payload.user;
      if (!name || this.users[name]) throw new Error('user must be new and unique');
      this.users[name] = { owes: {}, owed_by: {} };
      return this.publicUser(name);
    }
    if (url === '/iou') {
      const { lender, borrower, amount } = payload;
      if (!this.users[lender] || !this.users[borrower] || lender === borrower || typeof amount !== 'number') throw new Error('invalid IOU');
      this.users[lender].owed_by[borrower] = (this.users[lender].owed_by[borrower] || 0) + amount;
      this.users[borrower].owes[lender] = (this.users[borrower].owes[lender] || 0) + amount;
      return { users: [lender, borrower].sort().map(name => this.publicUser(name)) };
    }
    throw new Error('unknown URL');
  }
}
