class RestAPI:
    def __init__(self, database=None):
        self.users = {}
        if database:
            if isinstance(database, dict):
                items = database.items()
            else:
                items = ((user["name"], user) for user in database)
            for name, data in items:
                self.users[name] = {
                    "name": name,
                    "owes": dict(data.get("owes", {})),
                    "owed_by": dict(data.get("owed_by", {})),
                }

    def _user(self, name):
        if name not in self.users:
            raise ValueError(f"unknown user: {name}")
        user = self.users[name]
        user["balance"] = sum(user["owed_by"].values()) - sum(user["owes"].values())
        return user

    def _public_user(self, name):
        user = self._user(name)
        return {
            "name": user["name"],
            "owes": dict(user["owes"]),
            "owed_by": dict(user["owed_by"]),
            "balance": user["balance"],
        }

    def get(self, url, payload=None):
        if url != "/users":
            raise ValueError("unknown URL")
        names = payload.get("users") if payload else list(self.users)
        return {"users": [self._public_user(name) for name in sorted(names)]}

    def post(self, url, payload=None):
        payload = payload or {}
        if url == "/add":
            name = payload.get("user")
            if not name or name in self.users:
                raise ValueError("user must be new and unique")
            self.users[name] = {"name": name, "owes": {}, "owed_by": {}}
            return self._public_user(name)
        if url == "/iou":
            lender = payload.get("lender")
            borrower = payload.get("borrower")
            amount = payload.get("amount")
            if lender not in self.users or borrower not in self.users or lender == borrower:
                raise ValueError("invalid users")
            if not isinstance(amount, (int, float)):
                raise ValueError("invalid amount")
            self.users[lender]["owed_by"][borrower] = self.users[lender]["owed_by"].get(borrower, 0) + amount
            self.users[borrower]["owes"][lender] = self.users[borrower]["owes"].get(lender, 0) + amount
            return {"users": [self._public_user(name) for name in sorted((lender, borrower))]}
        raise ValueError("unknown URL")
