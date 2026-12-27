"""2x5 Widescreen Grid Launcher tailored for 320x170 CardputerZero."""

from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_TOP, card, draw_footer, draw_icon

APPS_GRID = [
    ("chrono", "数码时钟", "Chrono", "chrono"),
    ("net_radar", "WiFi雷达", "NetRadar", "wifi"),
    ("ble_radar", "蓝牙探测", "BLERadar", "ble"),
    ("signal_lab", "信号实验", "SignalLab", "signal"),
    ("file_vault", "档案管理", "FileVault", "vault"),
    ("hw_diag", "硬件诊断", "HWDiag", "hw"),
    ("macro_lab", "宏与脚本", "MacroLab", "macro"),
    ("toolbox", "口袋工具", "Toolbox", "toolbox"),
    ("settings", "系统设置", "Settings", "settings"),
    ("dashboard", "返回桌面", "Home", "home"),
]


class LauncherApp(BaseApp):
    app_id = "launcher"
    title_zh = "应用中心"
    title_en = "App Center"
    icon = "apps"

    COLS = 5
    ROWS = 2

    def __init__(self, ctx):
        super().__init__(ctx)
        self.idx = 0

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "LEFT":
            self.idx = (self.idx - 1) % len(APPS_GRID)
            return True
        if ev.name == "RIGHT":
            self.idx = (self.idx + 1) % len(APPS_GRID)
            return True
        if ev.name == "UP":
            self.idx = (self.idx - self.COLS) % len(APPS_GRID)
            return True
        if ev.name == "DOWN":
            self.idx = (self.idx + self.COLS) % len(APPS_GRID)
            return True
        if ev.name == "OK":
            self.ctx.go(APPS_GRID[self.idx][0])
            return True
        if ev.name == "BACK":
            self.ctx.go("dashboard")
            return True
        if ev.name == "NUM" and ev.char.isdigit():
            n = int(ev.char)
            target = 9 if n == 0 else n - 1
            if 0 <= target < len(APPS_GRID):
                self.idx = target
                self.ctx.go(APPS_GRID[target][0])
                return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        cw = 58
        ch = 58
        gap_x = 4
        gap_y = 6
        sx = 7
        sy = BODY_TOP + 6
        fn = get_font(9, bold=True)
        fk = get_font(7, mono=True)

        for i, (aid, lzh, len_, icon) in enumerate(APPS_GRID):
            r = i // self.COLS
            c = i % self.COLS
            x0 = sx + c * (cw + gap_x)
            y0 = sy + r * (ch + gap_y)
            sel = i == self.idx
            card(draw, (x0, y0, x0 + cw, y0 + ch), t, selected=sel, radius=6)
            if sel:
                draw.rounded_rectangle((x0 + 18, y0 + 2, x0 + cw - 18, y0 + 4), radius=1, fill=t.accent)
            # Shortcut digit
            key_lbl = "0" if i == 9 else str(i + 1)
            draw.text((x0 + 4, y0 + 3), key_lbl, font=fk, fill=t.accent if sel else t.text_mute)
            draw_icon(draw, icon, x0 + cw // 2, y0 + 24, t.accent if sel else t.text_dim, size=18)
            label = self.ctx.tr(lzh, len_)
            lw = int(draw.textlength(label, font=fn))
            draw.text((x0 + (cw - lw) // 2, y0 + 40), label, font=fn, fill=t.text if sel else t.text_dim)

        draw_footer(draw, t, [
            ("↑↓←→", self.ctx.tr("选择", "Select")),
            ("OK/1-9", self.ctx.tr("启动", "Launch")),
            ("ESC", self.ctx.tr("桌面", "Home")),
        ])
