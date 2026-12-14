import json


class ClassSystem:
    def __init__(self, data_path=None):
        from engine.paths import resource_path
        data_path = data_path or resource_path("data", "classes.json")
        self.data_path = data_path
        self.classes = {}
        self._load()

    def _load(self):
        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.classes = data.get("classes", {})
        except Exception:
            self.classes = {}

    def get_class(self, class_name):
        return self.classes.get(class_name)

    def get_base_attributes(self, class_name):
        cls = self.get_class(class_name)
        if cls:
            return cls.get("base_attributes", {})
        return {}

    def get_attribute_growth(self, class_name):
        cls = self.get_class(class_name)
        if cls:
            return cls.get("attribute_growth", {})
        return {}

    def list_classes(self):
        return list(self.classes.keys())
