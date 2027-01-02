class User {
  constructor(name) {
    this.name = name;
    this.owes = {};
    this.owed_by = {};
  }

  get balance() {
    const owedByOthers = Object.values(this.owed_by).reduce((a, b) => a + b, 0);
    const owedToOthers = Object.values(this.owes).reduce((a, b) => a + b, 0);
    return owedByOthers - owedToOthers;
  }

  toJSON() {
    return {
      name: this.name,
      owes: this.owes,
      owed_by: this.owed_by,
      balance: this.balance,
    };
  }
}

export class RestAPI {
  constructor(users = []) {
    this._users = users;
  }

  _user(name) {
    return this._users.find((u) => u.name === name);
  }

  _userObject(name) {
    const user = this._user(name);
    if (!user) return null;
    return user.toJSON();
  }

  get(url) {
    const [path, query] = url.split("?");
    if (path !== "/users") throw new Error(`unknown route: ${url}`);
    let names = null;
    if (query) {
      const params = new URLSearchParams(query);
      if (params.has("users")) {
        names = params.get("users").split(",").map((s) => s.trim());
      }
    }
    const users = names
      ? names.map((n) => this._userObject(n)).filter(Boolean)
      : this._users.map((u) => u.toJSON());
    users.sort((a, b) => a.name.localeCompare(b.name));
    return { users };
  }

  post(url, payload) {
    if (url === "/add") {
      const name = payload.user;
      if (this._user(name)) throw new Error(`user ${name} already exists`);
      const user = new User(name);
      this._users.push(user);
      return user.toJSON();
    }
    if (url === "/iou") {
      const { lender, borrower, amount } = payload;
      const l = this._user(lender);
      const b = this._user(borrower);
      if (!l) throw new Error(`unknown user: ${lender}`);
      if (!b) throw new Error(`unknown user: ${borrower}`);
      l.owed_by[borrower] = (l.owed_by[borrower] || 0) + amount;
      b.owes[lender] = (b.owes[lender] || 0) + amount;
      const users = [l.toJSON(), b.toJSON()].sort((a, b2) =>
        a.name.localeCompare(b2.name)
      );
      return { users };
    }
    throw new Error(`unknown route: ${url}`);
  }
}