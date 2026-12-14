class Attributes:
    def __init__(self, str=10, agi=10, vit=10, int=10, wis=10, luck=10):
        self.STR = str
        self.AGI = agi
        self.VIT = vit
        self.INT = int
        self.WIS = wis
        self.LUCK = luck

    def get(self, attr):
        return getattr(self, attr.upper(), 0)

    def set(self, attr, value):
        setattr(self, attr.upper(), value)

    def add(self, attr, value):
        current = self.get(attr)
        self.set(attr, current + value)

    def as_dict(self):
        return {"STR": self.STR, "AGI": self.AGI, "VIT": self.VIT, "INT": self.INT, "WIS": self.WIS, "LUCK": self.LUCK}

    @classmethod
    def from_dict(cls, data):
        return cls(
            str=data.get("STR", 10),
            agi=data.get("AGI", 10),
            vit=data.get("VIT", 10),
            int=data.get("INT", 10),
            wis=data.get("WIS", 10),
            luck=data.get("LUCK", 10)
        )
