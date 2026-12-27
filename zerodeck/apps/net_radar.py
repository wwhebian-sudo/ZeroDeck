"""Safe passive WiFi AP scanner & channel overview (no deauth/attacks)."""

from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, progress_bar, text_trunc
from ..sysinfo import scan_wifi


class NetRadarApp(BaseApp):
    app_id = "net_radar"
    title_zh = "WiFi 雷达"
    title_en = "NetRadar"
    icon = "wifi"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.nets = []
        self.is_live = False
        self.idx = 0
        self.scroll = 0
        self.show_detail = False

    def on_enter(self):
        self.nets, self.is_live = scan_wifi()
        self.idx = 0
        self.scroll = 0

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            if self.show_detail:
                self.show_detail = False
            else:
                self.ctx.go("launcher")
            return True
        if ev.name == "UP" and self.nets:
            self.idx = max(0, self.idx - 1)
            if self.idx < self.scroll:
                self.scroll = self.idx
            return True
        if ev.name == "DOWN" and self.nets:
            self.idx = min(len(self.nets) - 1, self.idx + 1)
            if self.idx >= self.scroll + 5:
                self.scroll = self.idx - 4
            return True
        if ev.name == "OK" and self.nets:
            self.show_detail = not self.show_detail
            return True
        if ev.name == "CHAR" and ev.char.lower() == "r":
            self.nets, self.is_live = scan_wifi()
            self.ctx.toast(self.ctx.tr("已刷新扫描", "Scan refreshed"))
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fm = get_font(9, mono=True)
        fb = get_font(9, bold=True)

        # Header summary bar
        card(draw, (8, BODY_TOP + 4, WIDTH - 8, BODY_TOP + 22), t, radius=4)
        mode_lbl = self.ctx.tr("实时扫描", "LIVE") if self.is_live else self.ctx.tr("演示数据", "DEMO")
        draw.text((14, BODY_TOP + 6), f"AP: {len(self.nets)}  ·  {mode_lbl} (Passive)", font=get_font(9), fill=t.accent)
        draw.text((254, BODY_TOP + 7), "CH  RSSI", font=fm, fill=t.text_mute)

        if self.show_detail and self.nets:
            n = self.nets[self.idx]
            card(draw, (8, BODY_TOP + 27, WIDTH - 8, BODY_BOTTOM - 5), t, selected=True, radius=6)
            draw.text((16, BODY_TOP + 34), text_trunc(draw, n["ssid"], fb, 280), font=get_font(12, bold=True), fill=t.text)
            rows = [
                ("BSSID", n["bssid"]),
                ("Signal", f"{n['signal']}% ({n['rssi']} dBm)"),
                ("Channel", f"CH {n['chan']}"),
                ("Security", n["sec"]),
            ]
            for i, (k, v) in enumerate(rows):
                y = BODY_TOP + 58 + i * 16
                draw.text((16, y), k, font=fm, fill=t.text_mute)
                draw.text((92, y), v, font=fm, fill=t.accent if i == 1 else t.text_dim)
            progress_bar(draw, (16, BODY_BOTTOM - 16, WIDTH - 16, BODY_BOTTOM - 10), n["signal"] / 100.0, t)
        else:
            vis = self.nets[self.scroll : self.scroll + 5]
            for i, n in enumerate(vis):
                real_i = self.scroll + i
                sel = real_i == self.idx
                y0 = BODY_TOP + 27 + i * 20
                card(draw, (8, y0, WIDTH - 8, y0 + 18), t, selected=sel, radius=4)
                draw.text((14, y0 + 3), text_trunc(draw, n["ssid"], fb, 140), font=fb, fill=t.text if sel else t.text_dim)
                sec_col = t.warn if n["sec"] == "Open" else t.text_mute
                draw.text((160, y0 + 3), n["sec"][:6], font=fm, fill=sec_col)
                progress_bar(draw, (206, y0 + 7, 246, y0 + 11), n["signal"] / 100.0, t, t.ok if n["signal"] > 70 else t.accent)
                draw.text((254, y0 + 3), f"{n['chan']:2d}  {n['rssi']:3d}", font=fm, fill=t.text if sel else t.text_dim)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Select")),
            ("OK", self.ctx.tr("详情", "Detail")),
            ("R", self.ctx.tr("重扫", "Rescan")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
