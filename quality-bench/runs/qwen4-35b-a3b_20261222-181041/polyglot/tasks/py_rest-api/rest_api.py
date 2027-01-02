class RestAPI:
    def __init__(self, database=None):
        self._users = {}  # name -> {"owes": {name: amt}, "owed_by": {name: amt}}
        if database:
            for name, data in database.items():
                self._users[name] = {
                    "owes": dict(data.get("owes", {})),
                    "owed_by": dict(data.get("owed_by", {})),
                }

    def _user_obj(self, name):
        data = self._users[name]
        owes = dict(data["owes"])
        owed_by = dict(data["owed_by"])
        balance = round(sum(owed_by.values()) - sum(owes.values()), 2)
        return {
            "name": name,
            "owes": owes,
            "owed_by": owed_by,
            "balance": balance,
        }

    def _add(self, name):
        if name not in self._users:
            self._users[name] = {"owes": {}, "owed_by": {}}

    def get(self, url, payload=None):
        if url == "/users":
            names = sorted(self._users)
            if payload and "users" in payload:
                wanted = set(payload["users"])
                names = [n for n in names if n in wanted]
            return {"users": [self._user_obj(n) for n in names]}
        if url == "/balance":
            return {"balance": self._user_obj(payload["user"])["balance"]}
        return {}

    def post(self, url, payload=None):
        if url == "/add":
            self._add(payload["user"])
            return self._user_obj(payload["user"])
        if url == "/iou":
            lender = payload["lender"]
            borrower = payload["borrower"]
            amount = float(payload["amount"])
            self._add(lender)
            self._add(borrower)
            self._users[borrower]["owes"][lender] = \
                self._users[borrower]["owes"].get(lender, 0) + amount
            self._users[lender]["owed_by"][borrower] = \
                self._users[lender]["owed_by"].get(borrower, 0) + amount
            names = sorted([lender, borrower])
            return {"users": [self._user_obj(n) for n in names]}
        return {}