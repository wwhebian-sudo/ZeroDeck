"""ZeroDeck Settings & About screen with live 4-theme switcher."""

from PIL import Image, ImageDraw
from .. import __app_name__, __version__
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer
from ..theme import THEME_ORDER, THEMES


class SettingsApp(BaseApp):
    app_id = "settings"
    title_zh = "系统设置"
    title_en = "Settings"
    icon = "settings"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.idx = 0
        self.show_about = False

    def _rows(self):
        c = self.ctx.config
        th = THEMES[c.theme]
        return [
            ("theme", self.ctx.tr("界面主题", "Theme"), self.ctx.tr(th.name_zh, th.name_en)),
            ("lang", self.ctx.tr("显示语言", "Language"), "中文" if c.lang == "zh" else "English"),
            ("clock", self.ctx.tr("时间制式", "Clock Format"), "24H" if c.clock_24h else "12H"),
            ("sec", self.ctx.tr("桌面秒针", "Show Seconds"), "ON" if c.show_seconds else "OFF"),
            ("sound", self.ctx.tr("按键音效", "UI Sound"), "ON" if c.sound else "OFF"),
            ("about", self.ctx.tr("关于 ZeroDeck", "About ZeroDeck"), f"v{__version__}"),
        ]

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            if self.show_about:
                self.show_about = False
            else:
                self.ctx.go("launcher")
            return True
        if self.show_about:
            if ev.name == "OK":
                self.show_about = False
            return True
        rows = self._rows()
        if ev.name == "UP":
            self.idx = (self.idx - 1) % len(rows)
            return True
        if ev.name == "DOWN":
            self.idx = (self.idx + 1) % len(rows)
            return True
        if ev.name in ("OK", "LEFT", "RIGHT"):
            key = rows[self.idx][0]
            c = self.ctx.config
            if key == "theme":
                i = THEME_ORDER.index(c.theme) if c.theme in THEME_ORDER else 0
                step = -1 if ev.name == "LEFT" else 1
                c.theme = THEME_ORDER[(i + step) % len(THEME_ORDER)]
            elif key == "lang":
                c.lang = "en" if c.lang == "zh" else "zh"
            elif key == "clock":
                c.clock_24h = not c.clock_24h
            elif key == "sec":
                c.show_seconds = not c.show_seconds
            elif key == "sound":
                c.sound = not c.sound
            elif key == "about" and ev.name == "OK":
                self.show_about = True
                return True
            c.save()
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fb = get_font(9, bold=True)
        fm = get_font(9, mono=True)

        if self.show_about:
            card(draw, (12, BODY_TOP + 8, WIDTH - 12, BODY_BOTTOM - 8), t, selected=True, radius=8)
            draw.text((24, BODY_TOP + 18), f"{__app_name__}  v{__version__}", font=get_font(14, bold=True), fill=t.accent)
            lines = [
                self.ctx.tr("原创 320x170 战术口袋工具箱", "Original 320x170 Tactical Multi-Tool"),
                "Target: M5Stack CardputerZero (CM0 Linux)",
                "UI: 4-Theme Glass HUD · Safe Modules Only",
                "Zero copied Flipper art, icons or code.",
            ]
            for i, line in enumerate(lines):
                draw.text((24, BODY_TOP + 44 + i * 16), line, font=fm, fill=t.text_dim if i > 0 else t.text)
            draw_footer(draw, t, [("OK/ESC", self.ctx.tr("返回", "Back"))])
            return

        rows = self._rows()
        fv = get_font(9)
        for i, (_, label, val) in enumerate(rows):
            sel = i == self.idx
            y0 = BODY_TOP + 6 + i * 21
            card(draw, (8, y0, WIDTH - 8, y0 + 19), t, selected=sel, radius=4)
            draw.text((16, y0 + 3), label, font=fb, fill=t.text if sel else t.text_dim)
            vw = int(draw.textlength(val, font=fv))
            draw.text((WIDTH - 16 - vw, y0 + 3), val, font=fv, fill=t.accent if sel else t.text_mute)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Select")),
            ("←→/OK", self.ctx.tr("切换", "Toggle")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
