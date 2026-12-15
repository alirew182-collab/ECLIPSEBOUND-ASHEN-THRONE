

class Route:
    """Один сюжетный маршрут с условиями доступности и последствиями."""

    def __init__(self, route_id, name, description, unlock_conditions=None, consequences=None, is_main=False):
        self.route_id = route_id
        self.name = name
        self.description = description
        self.unlock_conditions = unlock_conditions or {}  # {flag_id: True/False, var_id: min_value}
        self.consequences = consequences or {}  # описания последствий
        self.is_main = is_main
        self.unlocked = False
        self.completed = False
        self.branch_point = None  # глава, в которой маршрут ответвляется
        self.chapters = []  # список ID глав маршрута

    def check_unlock(self, story_flags, playthrough=1):
        """True when the flags, variables and cycle number in unlock_conditions are all met."""
        for flag_id, required in self.unlock_conditions.get("flags", {}).items():
            if story_flags.has_flag(flag_id) != required:
                return False
        for var_id, min_val in self.unlock_conditions.get("variables", {}).items():
            if story_flags.get(var_id) < min_val:
                return False
        return playthrough >= self.unlock_conditions.get("min_playthroughs", 1)

    def unlock(self):
        self.unlocked = True

    def complete(self):
        self.completed = True

    def as_dict(self):
        return {
            "route_id": self.route_id,
            "name": self.name,
            "description": self.description,
            "unlocked": self.unlocked,
            "completed": self.completed,
            "branch_point": self.branch_point,
            "chapters": self.chapters,
        }

    @classmethod
    def from_dict(cls, data):
        route = cls(
            route_id=data["route_id"],
            name=data.get("name", data["route_id"]),
            description=data.get("description", ""),
            unlock_conditions=data.get("unlock_conditions"),
            consequences=data.get("consequences"),
            is_main=data.get("is_main", False),
        )
        route.unlocked = data.get("unlocked", False)
        route.completed = data.get("completed", False)
        route.branch_point = data.get("branch_point")
        route.chapters = data.get("chapters", [])
        return route


class RouteManager:
    """Управление сюжетными маршрутами и развилками."""

    def __init__(self):
        self.routes = {}
        self.active_route = None
        self.route_history = []  # порядок пройденных маршрутов (для NG+)
        self.current_chapter = 1

    def add_route(self, route):
        self.routes[route.route_id] = route

    def get_route(self, route_id):
        return self.routes.get(route_id)

    def check_unlocks(self, story_flags, playthrough=1):
        """Unlock every route whose conditions are met; the latest branch becomes the active path.

        Returns the newly unlocked routes in branch order.
        """
        newly = [r for r in self.routes.values() if not r.unlocked and r.check_unlock(story_flags, playthrough)]
        newly.sort(key=lambda r: r.branch_point or 0)
        for route in newly:
            route.unlock()
            story_flags.set_route_flag(f"route_{route.route_id}")
            if route.branch_point and route.branch_point >= self._active_branch():
                self.set_active(route.route_id)
        return newly

    def _active_branch(self):
        route = self.routes.get(self.active_route)
        return (route.branch_point or 0) if route else 0

    def set_active(self, route_id):
        self.active_route = route_id
        if route_id not in self.route_history:
            self.route_history.append(route_id)

    def complete_route(self, route_id):
        route = self.get_route(route_id)
        if route:
            route.complete()

    def get_available_routes(self, story_flags):
        return [r for r in self.routes.values() if r.unlocked and not r.completed]

    def set_route_flag(self, flag_id, value=True):
        if not hasattr(self, '_route_flags'):
            self._route_flags = set()
        if value:
            self._route_flags.add(flag_id)
        else:
            self._route_flags.discard(flag_id)

    def has_route_flag(self, flag_id):
        if not hasattr(self, '_route_flags'):
            return False
        return flag_id in self._route_flags

    def as_dict(self):
        return {
            "routes": {rid: r.as_dict() for rid, r in self.routes.items()},
            "active_route": self.active_route,
            "route_history": self.route_history,
            "current_chapter": self.current_chapter,
            "route_flags": list(getattr(self, '_route_flags', set())),
        }

    @classmethod
    def from_dict(cls, data):
        rm = cls()
        for rid, rdata in data.get("routes", {}).items():
            route = Route.from_dict(rdata)
            rm.routes[rid] = route
        rm.active_route = data.get("active_route")
        rm.route_history = data.get("route_history", [])
        rm.current_chapter = data.get("current_chapter", 1)
        rm._route_flags = set(data.get("route_flags", []))
        return rm
