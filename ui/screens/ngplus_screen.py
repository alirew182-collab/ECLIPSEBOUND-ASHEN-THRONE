"""New Game+: summary of finished cycles and the start of a new one."""


from config import COLOR_GOLD, COLOR_TEXT, COLOR_TEXT_DIM, LOGICAL_WIDTH, STATE_CHARACTER_CREATION, STATE_ENDINGS
from localization.localization_manager import loc_text, t
from story import content
from ui.screens.base_screen import BaseScreen
from ui.ui_manager import MenuList


class NGPlusScreen(BaseScreen):
    def __init__(self, game):
        super().__init__(game)
        self.menu = MenuList(game, [], LOGICAL_WIDTH // 2, 520, width=380, height=50)

    def on_enter(self):
        profile = self.game.ngplus_profile()
        self.menu.set_items([
            (t("ngplus.start"), "start", bool(profile)),
            (t("ngplus.endings"), "endings"),
            (t("common.back"), "back"),
        ])

    def _select(self, action):
        if action == "start":
            self.game.ngplus_requested = True
            self.state_machine.replace(STATE_CHARACTER_CREATION)
        elif action == "endings":
            self.game.endings_mode = "gallery"
            self.state_machine.push(STATE_ENDINGS)
        else:
            self.back()

    def handle_event(self, event):
        if self.is_back(event):
            self.back()
            return
        self.menu.handle_event(event, self._select)

    def draw(self, surface):
        self.fill(surface)
        self.ui.draw_title(surface, t("ngplus.title"), 40)
        profile = self.game.ngplus_profile() or {}
        runs = profile.get("completed_playthroughs", [])
        count = len(runs)
        self.ui.draw_text(surface, t("ngplus.cycles", count=count), LOGICAL_WIDTH // 2, 100, size=20,
                          color=COLOR_TEXT, center=True)
        self.ui.draw_text(surface, t("ngplus.explain", percent=25 * (count + 1) if count else 25),
                          LOGICAL_WIDTH // 2 - 400, 140, size=17, width=800, color=COLOR_TEXT_DIM)
        endings = {e["ending_id"]: e for e in content.load("story_endings").get("endings", [])}
        y = 250
        for run in runs[-6:]:
            ending = endings.get(run.get("ending_id"), {})
            minutes = int(run.get("play_time_seconds", 0)) // 60
            self.ui.draw_text(surface, t("ngplus.run", n=run.get("playthrough_id", "?"),
                                         ending=loc_text(ending.get("name"), run.get("ending_id", "?")),
                                         minutes=minutes),
                              LOGICAL_WIDTH // 2 - 400, y, size=18, color=COLOR_GOLD)
            y += 30
        if not runs:
            self.ui.draw_text(surface, t("ngplus.none"), LOGICAL_WIDTH // 2, 300, size=18, color=COLOR_TEXT_DIM,
                              center=True)
        self.menu.draw(surface, self.ui)
