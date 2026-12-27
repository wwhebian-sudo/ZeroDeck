"""7-Segment Clock, Stopwatch, Countdown & Pomodoro timer."""

import datetime
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_TOP, WIDTH, card, draw_7seg_digit, draw_footer, progress_bar


class ChronoApp(BaseApp):
    app_id = "chrono"
    title_zh = "数码管时钟"
    title_en = "Chrono"
    icon = "chrono"

    MODES = [("clock", "时钟", "Clock"), ("sw", "秒表", "Timer"), ("pomo", "番茄钟", "Focus")]

    def __init__(self, ctx):
        super().__init__(ctx)
        self.mode = 0
        self.sw_running = False
        self.sw_elapsed = 0.0
        self.pomo_running = False
        self.pomo_total = 25 * 60
        self.pomo_left = 25 * 60

    def on_tick(self, dt: float):
        if self.sw_running:
            self.sw_elapsed += dt
        if self.pomo_running:
            self.pomo_left = max(0.0, self.pomo_left - dt)
            if self.pomo_left <= 0:
                self.pomo_running = False
                self.ctx.toast(self.ctx.tr("专注计时完成！", "Focus session done!"))

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "LEFT":
            self.mode = (self.mode - 1) % len(self.MODES)
            return True
        if ev.name == "RIGHT":
            self.mode = (self.mode + 1) % len(self.MODES)
            return True
        if ev.name == "OK":
            if self.mode == 1:
                self.sw_running = not self.sw_running
            elif self.mode == 2:
                self.pomo_running = not self.pomo_running
            else:
                self.ctx.config.clock_24h = not self.ctx.config.clock_24h
                self.ctx.config.save()
            return True
        if ev.name == "CHAR" and ev.char.lower() == "r":
            if self.mode == 1:
                self.sw_elapsed = 0.0
                self.sw_running = False
            elif self.mode == 2:
                self.pomo_left = self.pomo_total
                self.pomo_running = False
            return True
        if ev.name == "BACK":
            self.ctx.go("launcher")
            return True
        return False

    def _draw_big_digits(self, draw, text: str, y: int):
        t = self.ctx.theme
        dw, dh, th = 28, 52, 5
        colon_w = 10
        total_w = sum(colon_w if ch == ":" else (dw + 6) for ch in text) - 6
        x = (WIDTH - total_w) // 2
        for ch in text:
            if ch == ":":
                on = int(self.ctx.frame_time * 2) % 2 == 0 or self.mode != 0
                c = t.accent if on else t.bar_bg
                draw.ellipse((x + 1, y + 14, x + 7, y + 20), fill=c)
                draw.ellipse((x + 1, y + 32, x + 7, y + 38), fill=c)
                x += colon_w
            else:
                draw_7seg_digit(draw, x, y, dw, dh, th, ch, t.accent, t.bar_bg)
                x += dw + 6

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        # Mode tabs
        ft = get_font(9, bold=True)
        tw = 96
        sx = 10
        for i, (_, lzh, len_) in enumerate(self.MODES):
            sel = i == self.mode
            x0 = sx + i * (tw + 6)
            card(draw, (x0, BODY_TOP + 5, x0 + tw, BODY_TOP + 22), t, selected=sel, radius=4)
            lbl = self.ctx.tr(lzh, len_)
            lw = int(draw.textlength(lbl, font=ft))
            draw.text((x0 + (tw - lw) // 2, BODY_TOP + 7), lbl, font=ft, fill=t.accent if sel else t.text_dim)

        # Display panel
        card(draw, (10, BODY_TOP + 28, WIDTH - 10, BODY_TOP + 126), t, radius=8)
        fs = get_font(10, mono=True)
        if self.mode == 0:
            now = datetime.datetime.now()
            fmt = "%H:%M:%S" if self.ctx.config.clock_24h else "%I:%M:%S"
            self._draw_big_digits(draw, now.strftime(fmt), BODY_TOP + 42)
            sub = now.strftime("%Y-%m-%d  ") + ("24H" if self.ctx.config.clock_24h else now.strftime("%p"))
            sw = int(draw.textlength(sub, font=fs))
            draw.text(((WIDTH - sw) // 2, BODY_TOP + 104), sub, font=fs, fill=t.text_dim)
        elif self.mode == 1:
            m, rem = divmod(self.sw_elapsed, 60)
            s, ms = int(rem), int((rem - int(rem)) * 100)
            self._draw_big_digits(draw, f"{int(m):02d}:{s:02d}:{ms:02d}", BODY_TOP + 42)
            state = self.ctx.tr("运行中", "RUNNING") if self.sw_running else self.ctx.tr("已暂停", "PAUSED")
            sw = int(draw.textlength(state, font=fs))
            draw.text(((WIDTH - sw) // 2, BODY_TOP + 104), state, font=fs, fill=t.ok if self.sw_running else t.warn)
        else:
            m, s = divmod(int(self.pomo_left), 60)
            self._draw_big_digits(draw, f"{m:02d}:{s:02d}", BODY_TOP + 40)
            progress_bar(draw, (38, BODY_TOP + 103, WIDTH - 38, BODY_TOP + 111), self.pomo_left / self.pomo_total, t, t.accent)

        ok_lbl = self.ctx.tr("12/24h", "12/24h") if self.mode == 0 else self.ctx.tr("启停", "Start/Stop")
        draw_footer(draw, t, [
            ("←→", self.ctx.tr("模式", "Mode")),
            ("OK", ok_lbl),
            ("R", self.ctx.tr("重置", "Reset")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
