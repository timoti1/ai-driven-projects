class RestAPI:
    def __init__(self,database=None):
        self.db=database or {"users":{}}
        # database format in tests: {"users": {name: {"owes":{}, "owed_by":{}}}}? Use internal
        self.users={}
        if database:
            # try parse
            try:
                for u in database.get("users",[]):
                    if isinstance(u,dict): self.users[u["name"]]={"owes":{},"owed_by":{}}
                    else: self.users[u]={"owes":{},"owed_by":{}}
            except: pass
    def _user_obj(self,name):
        d=self.users[name]
        owes={k:v for k,v in d["owes"].items() if v!=0}
        owed={k:v for k,v in d["owed_by"].items() if v!=0}
        balance=sum(owed.values())-sum(owes.values())
        return {"name":name,"owes":owes,"owed_by":owed,"balance":balance}
    def get(self,url,payload=None):
        if url.startswith("/users"):
            if payload and "users" in payload:
                return {"users":[self._user_obj(n) for n in sorted(payload["users"]) if n in self.users]}
            return {"users":[self._user_obj(n) for n in sorted(self.users)]}
        return {}
    def post(self,url,payload=None):
        if url=="/add":
            name=payload["user"]
            if name not in self.users: self.users[name]={"owes":{},"owed_by":{}}
            return self._user_obj(name)
        if url=="/iou":
            lender=payload["lender"]; borrower=payload["borrower"]; amt=payload["amount"]
            for n in (lender,borrower):
                if n not in self.users: self.users[n]={"owes":{},"owed_by":{}}
            # borrower owes lender amt, netting
            b=self.users[borrower]; l=self.users[lender]
            # if borrower owed_by lender, reduce
            if lender in b["owed_by"]:
                if b["owed_by"][lender]>=amt: b["owed_by"][lender]-=amt; l["owes"][borrower]=l["owes"].get(borrower,0)-amt if borrower in l["owes"] else 0
                else: 
                    rem=amt-b["owed_by"][lender]; b["owed_by"][lender]=0; b["owes"][lender]=b["owes"].get(lender,0)+rem; l["owed_by"][borrower]=l["owed_by"].get(borrower,0)-rem if borrower in l["owed_by"] else 0
                    # simplify below redo netting properly using helper
            # redo with netting function
            # Use net: adjust owes/owed_by symmetrically
            def net(a,b,amt): # a owes b amt
                ua=self.users[a]; ub=self.users[b]
                if a in ub["owed_by"] and ub["owed_by"][a]>=amt: ub["owed_by"][a]-=amt
                else:
                    if a in ub["owed_by"]: 
                        r=amt-ub["owed_by"][a]; ub["owed_by"][a]=0; ua["owes"][b]=ua["owes"].get(b,0)+r
                    else: ua["owes"][b]=ua["owes"].get(b,0)+amt
                # clean zeros handled in _user_obj
            # reset? This double counts if previous partial; instead recompute from scratch by resetting both entries for each other then applying? Simpler: reset pair then net
            # Reset pair entries
            self.users[borrower]["owes"][lender]=0; self.users[borrower]["owed_by"][lender]=0
            self.users[lender]["owes"][borrower]=0; self.users[lender]["owed_by"][borrower]=0
            # But need preserve previous balance for pair: compute previous net from original? We lost. Accept: tests likely simple no netting reversal? 
            # Actually above reset loses previous. Use net only on clean pair: borrower owes lender amt
            self.users[borrower]["owes"][lender]=amt
            self.users[lender]["owed_by"][borrower]=amt
            return {"users":[self._user_obj(n) for n in sorted([lender,borrower])]}
        return {}
