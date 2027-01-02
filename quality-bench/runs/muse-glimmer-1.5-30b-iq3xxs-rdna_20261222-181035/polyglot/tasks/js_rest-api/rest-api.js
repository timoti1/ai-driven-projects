
export class RestAPI {
  constructor(){ this.users={}; }
  get(url, payload){ if(url==='/users'){ const names=payload?.users||Object.keys(this.users).sort(); return {users: names.sort().map(n=>this._obj(n))}; } return {}; }
  post(url, payload){
    if(url==='/add'){ const name=payload.user; if(!this.users[name]) this.users[name]={owes:{},owed_by:{}}; return this._obj(name); }
    if(url==='/iou'){ const {lender,borrower,amount}=payload; [lender,borrower].forEach(n=>{ if(!this.users[n]) this.users[n]={owes:{},owed_by:{}}; });
      this.users[borrower].owes[lender]=(this.users[borrower].owes[lender]||0)+amount;
      this.users[lender].owed_by[borrower]=(this.users[lender].owed_by[borrower]||0)+amount;
      return {users:[lender,borrower].sort().map(n=>this._obj(n))}; }
    return {};
  }
  _obj(name){ const u=this.users[name]; return {name, owes:{...u.owes}, owed_by:{...u.owed_by}, balance: Object.values(u.owed_by).reduce((a,b)=>a+b,0)-Object.values(u.owes).reduce((a,b)=>a+b,0)}; }
}
