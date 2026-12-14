class Economy:
    def __init__(self):
        self.gold = 0
        self.transaction_log = []

    def add_gold(self, amount, source="unknown"):
        self.gold += amount
        self.transaction_log.append({"type": "gain", "amount": amount, "source": source})

    def spend_gold(self, amount, reason="unknown"):
        if self.gold >= amount:
            self.gold -= amount
            self.transaction_log.append({"type": "spend", "amount": amount, "reason": reason})
            return True
        return False

    def as_dict(self):
        return {"gold": self.gold, "transactions": self.transaction_log[-50:]}

    @classmethod
    def from_dict(cls, data):
        eco = cls()
        eco.gold = data.get("gold", 0)
        eco.transaction_log = data.get("transactions", [])
        return eco
