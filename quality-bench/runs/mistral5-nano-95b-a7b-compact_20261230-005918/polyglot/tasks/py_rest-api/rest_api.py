class RestAPI:
    def __init__(self, database=None):
        self.users = {}
        if database:
            for name, user in database.items():
                self.users[name] = self._normalize_user(name, user)

    @staticmethod
    def _normalize_user(name, user):
        return {
            "name": name,
            "owes": dict(user.get("owes", {})),
            "owed_by": dict(user.get("owed_by", {})),
        }

    def _public_user(self, name):
        user = self.users[name]
        balance = sum(user["owed_by"].values()) - sum(user["owes"].values())
        return {
            "name": name,
            "owes": dict(user["owes"]),
            "owed_by": dict(user["owed_by"]),
            "balance": str(balance),
        }

    def get(self, url, payload=None):
        if url != "/users":
            raise ValueError(f"unknown URL: {url}")
        payload = payload or {}
        names = payload.get("users")
        if names is None:
            names = sorted(self.users)
        else:
            names = sorted(names)
        return {"users": [self._public_user(name) for name in names]}

    def post(self, url, payload=None):
        payload = payload or {}
        if url == "/add":
            name = payload["user"]
            if name in self.users:
                raise ValueError(f"user already exists: {name}")
            self.users[name] = {"name": name, "owes": {}, "owed_by": {}}
            return self._public_user(name)
        if url == "/iou":
            lender = payload["lender"]
            borrower = payload["borrower"]
            amount = payload["amount"]
            if lender not in self.users or borrower not in self.users:
                raise ValueError("unknown user")
            if lender == borrower:
                raise ValueError("lender and borrower must be different")
            self.users[lender]["owes"][borrower] = self.users[lender]["owes"].get(borrower, 0) + amount
            self.users[borrower]["owed_by"][lender] = self.users[borrower]["owed_by"].get(lender, 0) + amount
            return {"users": [self._public_user(name) for name in sorted((lender, borrower))]}
        raise ValueError(f"unknown URL: {url}")
