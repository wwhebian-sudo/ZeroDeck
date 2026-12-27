"""Original animated tactical HUD dashboard (NOT a Flipper dolphin screen)."""

import datetime
import math
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, draw_icon, progress_bar
from ..sysinfo import get_system_stats


class DashboardApp(BaseApp):
    app_id = "dashboard"
    title_zh = "ZeroDeck"
    title_en = "ZeroDeck"
    icon = "home"

    DOCK = [
        ("launcher", "应用", "Apps", "apps"),
        ("chrono", "时钟", "Clock", "chrono"),
        ("net_radar", "WiFi", "WiFi", "wifi"),
        ("signal_lab", "信号", "Lab", "signal"),
        ("hw_diag", "诊断", "Diag", "hw"),
    ]

    def __init__(self, ctx):
        super().__init__(ctx)
        self.dock_idx = 0
        self.stats = get_system_stats()
        self._last_poll = 0.0

    def on_enter(self):
        self.stats = get_system_stats()

    def on_tick(self, dt: float):
        self._last_poll += dt
        if self._last_poll >= 2.0:
            self._last_poll = 0.0
            self.stats = get_system_stats()

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name in ("LEFT",):
            self.dock_idx = (self.dock_idx - 1) % len(self.DOCK)
            return True
        if ev.name in ("RIGHT",):
            self.dock_idx = (self.dock_idx + 1) % len(self.DOCK)
            return True
        if ev.name in ("OK", "UP"):
            self.ctx.go(self.DOCK[self.dock_idx][0])
            return True
        if ev.name == "DOWN" or ev.name == "TAB":
            self.ctx.go("launcher")
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        now = datetime.datetime.now()
        phase = self.ctx.frame_time * 2.2

        # Left panel: Original animated Pulse Core radar
        card(draw, (8, BODY_TOP + 5, 118, BODY_TOP + 98), t, radius=7)
        cx, cy = 63, BODY_TOP + 48
        # Concentric rings
        for r, col in ((34, t.border), (23, t.border), (12, t.accent_dim)):
            draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=1)
        # Crosshair
        draw.line([(cx - 38, cy), (cx + 38, cy)], fill=t.border, width=1)
        draw.line([(cx, cy - 38), (cx, cy + 38)], fill=t.border, width=1)
        # Rotating radar sweep arc & blip
        ang_deg = (phase * 48) % 360
        draw.pieslice((cx - 33, cy - 33, cx + 33, cy + 33), ang_deg - 38, ang_deg, fill=t.accent_soft)
        ang = math.radians(ang_deg)
        draw.line([(cx, cy), (cx + int(math.cos(ang) * 33), cy + int(math.sin(ang) * 33))], fill=t.accent, width=2)
        # Core breathing dot
        pr = 4 + int(1.5 * (0.5 + 0.5 * math.sin(phase * 1.7)))
        draw.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), fill=t.accent)
        # Orbiting blip
        bx = cx + int(math.cos(phase * 0.5 + 1.2) * 23)
        by = cy + int(math.sin(phase * 0.5 + 1.2) * 23)
        draw.ellipse((bx - 2, by - 2, bx + 2, by + 2), fill=t.ok)

        fl = get_font(8, bold=True)
        lbl = "ZERO CORE · CM0"
        lw = int(draw.textlength(lbl, font=fl))
        draw.text((8 + (110 - lw) // 2, BODY_TOP + 82), lbl, font=fl, fill=t.text_dim)

        # Right panel: Big time + Telemetry gauges
        card(draw, (124, BODY_TOP + 5, WIDTH - 8, BODY_TOP + 98), t, radius=7)
        time_fmt = "%H:%M" if self.ctx.config.clock_24h else "%I:%M"
        sec_str = f":{now.strftime('%S')}" if self.ctx.config.show_seconds else ""
        ft = get_font(26, bold=True, mono=True)
        fs = get_font(12, mono=True)
        draw.text((134, BODY_TOP + 10), now.strftime(time_fmt), font=ft, fill=t.text)
        draw.text((222, BODY_TOP + 22), sec_str, font=fs, fill=t.accent)
        fd = get_font(9)
        weekday_zh = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][now.weekday()]
        date_str = f"{now.strftime('%Y-%m-%d')} {weekday_zh}" if self.ctx.is_zh else now.strftime("%a %Y-%m-%d")
        draw.text((134, BODY_TOP + 40), date_str, font=fd, fill=t.text_dim)

        # Telemetry bars
        cpu = self.stats["cpu_pct"]
        ram_pct = int(self.stats["ram_used_mb"] * 100 / max(1, self.stats["ram_total_mb"]))
        temp = self.stats["temp_c"]
        fm = get_font(8, mono=True)

        draw.text((134, BODY_TOP + 55), f"CPU {cpu:2d}%", font=fm, fill=t.text_dim)
        progress_bar(draw, (182, BODY_TOP + 57, 268, BODY_TOP + 63), cpu / 100.0, t, t.accent)
        draw.text((273, BODY_TOP + 55), f"{temp:.0f}°C", font=fm, fill=t.warn if temp > 65 else t.ok)

        draw.text((134, BODY_TOP + 69), f"RAM {ram_pct:2d}%", font=fm, fill=t.text_dim)
        progress_bar(draw, (182, BODY_TOP + 71, 268, BODY_TOP + 77), ram_pct / 100.0, t, t.ok)
        draw.text((273, BODY_TOP + 69), f"{self.stats['ram_used_mb']}M", font=fm, fill=t.text_dim)

        ip_label = f"IP {self.stats['ip']}  ·  UP {self.stats['uptime'][:5]}"
        draw.text((134, BODY_TOP + 83), ip_label, font=fm, fill=t.text_mute)

        # Bottom quick dock (5 rounded cards)
        dw = 58
        gap = 4
        sx = 8
        y0 = BODY_TOP + 103
        y1 = BODY_BOTTOM - 3
        fn = get_font(9, bold=True)
        for i, (aid, lzh, len_, icon) in enumerate(self.DOCK):
            x0 = sx + i * (dw + gap)
            sel = i == self.dock_idx
            card(draw, (x0, y0, x0 + dw, y1), t, selected=sel, radius=5)
            draw_icon(draw, icon, x0 + 14, (y0 + y1) // 2, t.accent if sel else t.text_dim, size=12)
            label = self.ctx.tr(lzh, len_)
            draw.text((x0 + 25, (y0 + y1) // 2 - 6), label, font=fn, fill=t.text if sel else t.text_dim)

        draw_footer(draw, t, [
            ("←→", self.ctx.tr("切换", "Move")),
            ("OK", self.ctx.tr("打开", "Open")),
            ("TAB", self.ctx.tr("全部应用", "All Apps")),
        ])
