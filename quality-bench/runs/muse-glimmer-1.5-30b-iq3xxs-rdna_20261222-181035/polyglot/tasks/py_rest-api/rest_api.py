
class RestAPI:
    def __init__(self, database=None):
        self.users={}  # name -> {"owes":{},"owed_by":{}}
        if database:
            for u in database.get("users",[]):
                self.users[u["name"]]={"owes":{},"owed_by":{}}
    def _user_obj(self, name):
        d=self.users[name]
        return {"name":name, "owes":dict(d["owes"]), "owed_by":dict(d["owed_by"]), "balance": round(sum(d["owed_by"].values())-sum(d["owes"].values()),2) if False else float(sum(d["owed_by"].values())-sum(d["owes"].values()))}
    def get(self, url, payload=None):
        if url=="/users":
            names=payload.get("users") if payload and "users" in payload else sorted(self.users)
            return {"users":[self._user_obj(n) for n in sorted(names)]}
        return {}
    def post(self, url, payload=None):
        if url=="/add":
            name=payload["user"]
            if name not in self.users: self.users[name]={"owes":{},"owed_by":{}}
            return self._user_obj(name)
        if url=="/iou":
            lender,borrower,amt=payload["lender"],payload["borrower"],payload["amount"]
            for n in [lender,borrower]:
                if n not in self.users: self.users[n]={"owes":{},"owed_by":{}}
            self.users[borrower]["owes"][lender]=self.users[borrower]["owes"].get(lender,0)+amt
            self.users[lender]["owed_by"][borrower]=self.users[lender]["owed_by"].get(borrower,0)+amt
            return {"users":[self._user_obj(n) for n in sorted([lender,borrower])]}
        return {}
