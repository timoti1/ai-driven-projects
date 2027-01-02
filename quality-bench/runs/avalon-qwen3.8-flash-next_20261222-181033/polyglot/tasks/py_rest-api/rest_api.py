import json


class RestAPI:
    def __init__(self, database=None):
        if database is None:
            database = {"users": []}
        self.database = database
        for user in self.database["users"]:
            user.setdefault("owes", {})
            user.setdefault("owed_by", {})
            user.setdefault(
                "balance",
                float(sum(user["owed_by"].values()) - sum(user["owes"].values())),
            )

    def _find(self, name):
        for user in self.database["users"]:
            if user["name"] == name:
                return user
        return None

    def _user_view(self, user):
        owes = {name: float(amount) for name, amount in user["owes"].items() if amount}
        owed_by = {
            name: float(amount) for name, amount in user["owed_by"].items() if amount
        }
        balance = float(sum(owed_by.values()) - sum(owes.values()))
        return {
            "name": user["name"],
            "owes": owes,
            "owed_by": owed_by,
            "balance": balance,
        }

    def get(self, url, payload=None):
        if url != "/users":
            raise ValueError("unknown url: " + url)
        if payload is None:
            users = sorted(self.database["users"], key=lambda user: user["name"])
            return json.dumps({"users": [self._user_view(u) for u in users]})
        names = json.loads(payload)["users"]
        users = [
            self._user_view(user)
            for user in sorted(self.database["users"], key=lambda u: u["name"])
            if user["name"] in names
        ]
        return json.dumps({"users": users})

    def post(self, url, payload=None):
        if url == "/add":
            data = json.loads(payload)
            name = data["user"]
            user = {"name": name, "owes": {}, "owed_by": {}, "balance": 0.0}
            self.database["users"].append(user)
            return json.dumps(self._user_view(user))
        if url == "/iou":
            data = json.loads(payload)
            lender = self._find(data["lender"])
            borrower = self._find(data["borrower"])
            amount = data["amount"]

            # Amount the lender is already owed by the borrower (net position).
            existing = lender["owed_by"].get(borrower["name"], 0) - lender["owes"].get(
                borrower["name"], 0
            )
            net = existing + amount
            if net > 0:
                lender["owed_by"][borrower["name"]] = net
                lender["owes"].pop(borrower["name"], None)
                borrower["owes"][lender["name"]] = net
                borrower["owed_by"].pop(lender["name"], None)
            elif net == 0:
                lender["owed_by"].pop(borrower["name"], None)
                lender["owes"].pop(borrower["name"], None)
                borrower["owed_by"].pop(lender["name"], None)
                borrower["owes"].pop(lender["name"], None)
            else:
                lender["owes"][borrower["name"]] = -net
                lender["owed_by"].pop(borrower["name"], None)
                borrower["owed_by"][lender["name"]] = -net
                borrower["owes"].pop(lender["name"], None)

            updated = [self._user_view(lender), self._user_view(borrower)]
            updated.sort(key=lambda user: user["name"])
            return json.dumps({"users": updated})
        raise ValueError("unknown url: " + url)
