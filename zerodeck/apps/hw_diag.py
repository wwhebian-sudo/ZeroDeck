"""CardputerZero hardware diagnostics: telemetry, pinout, I2C bus & key tester."""

from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, progress_bar
from ..sysinfo import get_system_stats, scan_i2c


class HWDiagApp(BaseApp):
    app_id = "hw_diag"
    title_zh = "硬件诊断"
    title_en = "HWDiag"
    icon = "hw"

    TABS = [("sys", "状态", "Status"), ("pin", "引脚图", "Pinout"), ("i2c", "I2C", "I2C"), ("key", "按键", "Keys")]

    def __init__(self, ctx):
        super().__init__(ctx)
        self.tab = 0
        self.stats = get_system_stats()
        self.i2c_addrs = []
        self.i2c_live = False
        self.last_key = "-"
        self.key_count = 0

    def on_enter(self):
        self.stats = get_system_stats()
        self.i2c_addrs, self.i2c_live = scan_i2c()

    def on_key(self, ev: KeyEvent) -> bool:
        self.last_key = f"{ev.name}" + (f" ({ev.char})" if ev.char else "")
        self.key_count += 1
        if ev.name == "BACK":
            self.ctx.go("launcher")
            return True
        if ev.name == "LEFT":
            self.tab = (self.tab - 1) % len(self.TABS)
            return True
        if ev.name == "RIGHT":
            self.tab = (self.tab + 1) % len(self.TABS)
            return True
        return True

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        ft = get_font(9, bold=True)
        fm = get_font(9, mono=True)

        # Tabs
        tw = 72
        for i, (_, lzh, len_) in enumerate(self.TABS):
            x0 = 8 + i * (tw + 5)
            sel = i == self.tab
            card(draw, (x0, BODY_TOP + 5, x0 + tw, BODY_TOP + 22), t, selected=sel, radius=4)
            lbl = self.ctx.tr(lzh, len_)
            lw = int(draw.textlength(lbl, font=ft))
            draw.text((x0 + (tw - lw) // 2, BODY_TOP + 7), lbl, font=ft, fill=t.accent if sel else t.text_dim)

        card(draw, (8, BODY_TOP + 27, WIDTH - 8, BODY_BOTTOM - 5), t, radius=6)

        if self.tab == 0:
            s = self.stats
            ram_pct = int(s["ram_used_mb"] * 100 / max(1, s["ram_total_mb"]))
            rows = [
                ("CPU", s["cpu_pct"] / 100.0, f"{s['cpu_pct']}%  ({s['temp_c']:.1f}°C)", t.accent),
                ("RAM", ram_pct / 100.0, f"{s['ram_used_mb']}/{s['ram_total_mb']} MB", t.ok),
                ("DISK", s.get("disk_pct", 34) / 100.0, f"{s.get('disk_pct', 34)}% used", t.warn),
                ("BAT", s["battery_pct"] / 100.0, f"{s['battery_pct']}% (BQ27220)", t.ok),
            ]
            for i, (k, val, txt, col) in enumerate(rows):
                y = BODY_TOP + 36 + i * 20
                draw.text((16, y), k, font=fm, fill=t.text_dim)
                progress_bar(draw, (58, y + 3, 188, y + 10), val, t, col)
                draw.text((196, y), txt, font=fm, fill=t.text)
        elif self.tab == 1:
            draw.text((16, BODY_TOP + 33), "CardputerZero · EXT 2.54-14P & Grove", font=ft, fill=t.accent)
            pins = [
                "5V   3V3  GND  RST  D+*  D-*  SCK",
                "MOSI MISO CS   SDA  SCL  TX   RX ",
                "Grove HY2.0-4P: GND | 5V | SDA | SCL",
                "Note: Power off before swapping Cap!",
            ]
            for i, line in enumerate(pins):
                col = t.warn if i == 3 else (t.text if i < 2 else t.ok)
                draw.text((16, BODY_TOP + 51 + i * 16), line, font=fm, fill=col)
        elif self.tab == 2:
            mode = "LIVE" if self.i2c_live else "DEMO"
            draw.text((16, BODY_TOP + 34), f"I2C Bus 1 Scan ({mode})", font=ft, fill=t.accent)
            for i, addr in enumerate(self.i2c_addrs[:5]):
                draw.text((18, BODY_TOP + 52 + i * 14), f"● {addr}", font=fm, fill=t.ok)
        else:
            draw.text((16, BODY_TOP + 36), self.ctx.tr("46键矩阵输入测试 (按任意键)", "46-Key Input Test (press any key)"), font=ft, fill=t.accent)
            draw.text((16, BODY_TOP + 60), f"Last Key : {self.last_key}", font=get_font(12, bold=True, mono=True), fill=t.text)
            draw.text((16, BODY_TOP + 84), f"Events   : {self.key_count}", font=fm, fill=t.text_dim)

        draw_footer(draw, t, [
            ("←→", self.ctx.tr("标签页", "Tab")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
