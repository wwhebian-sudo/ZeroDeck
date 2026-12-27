"""Safe passive BLE device radar (no BLE spam/spoofing)."""

import math
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, text_trunc
from ..sysinfo import scan_ble


class BleRadarApp(BaseApp):
    app_id = "ble_radar"
    title_zh = "蓝牙探测器"
    title_en = "BLERadar"
    icon = "ble"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.devs = []
        self.is_live = False
        self.idx = 0

    def on_enter(self):
        self.devs, self.is_live = scan_ble()
        self.idx = 0

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            self.ctx.go("launcher")
            return True
        if ev.name == "UP" and self.devs:
            self.idx = (self.idx - 1) % len(self.devs)
            return True
        if ev.name == "DOWN" and self.devs:
            self.idx = (self.idx + 1) % len(self.devs)
            return True
        if ev.name == "CHAR" and ev.char.lower() == "r":
            self.devs, self.is_live = scan_ble()
            self.ctx.toast(self.ctx.tr("BLE 列表已刷新", "BLE refreshed"))
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fm = get_font(8, mono=True)
        fn = get_font(9, bold=True)

        # Left radar circle
        card(draw, (8, BODY_TOP + 5, 114, BODY_BOTTOM - 5), t, radius=6)
        cx, cy = 61, BODY_TOP + 62
        for r in (42, 28, 14):
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=t.border, width=1)
        ang = (self.ctx.frame_time * 90) % 360
        draw.pieslice((cx - 41, cy - 41, cx + 41, cy + 41), ang - 35, ang, fill=t.accent_soft)
        rad = math.radians(ang)
        draw.line([(cx, cy), (cx + int(math.cos(rad) * 41), cy + int(math.sin(rad) * 41))], fill=t.accent, width=1)

        # Plot devices
        for i, d in enumerate(self.devs):
            dist = max(8, min(39, int((-d["rssi"] - 35) * 0.72)))
            a = i * 1.32 + 0.4
            px = cx + int(math.cos(a) * dist)
            py = cy + int(math.sin(a) * dist)
            sel = i == self.idx
            r_dot = 4 if sel else 2
            draw.ellipse((px - r_dot, py - r_dot, px + r_dot, py + r_dot), fill=t.accent if sel else t.ok)

        mode_txt = "LIVE" if self.is_live else "DEMO"
        draw.text((16, BODY_BOTTOM - 19), f"{len(self.devs)} DEVS · {mode_txt}", font=fm, fill=t.text_dim)

        # Right list
        for i, d in enumerate(self.devs[:5]):
            y0 = BODY_TOP + 5 + i * 25
            sel = i == self.idx
            card(draw, (120, y0, WIDTH - 8, y0 + 22), t, selected=sel, radius=4)
            draw.text((126, y0 + 2), text_trunc(draw, d["name"], fn, 130), font=fn, fill=t.text if sel else t.text_dim)
            draw.text((126, y0 + 12), f"{d['mac']} · {d['type']}", font=fm, fill=t.text_mute)
            draw.text((WIDTH - 48, y0 + 6), f"{d['rssi']}dB", font=fm, fill=t.accent if sel else t.ok)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Select")),
            ("R", self.ctx.tr("重扫", "Rescan")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
