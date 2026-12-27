"""Pocket Toolbox: Base Converter, RNG Dice/Coin, and Neon Snake mini-game."""

import random
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer


class ToolboxApp(BaseApp):
    app_id = "toolbox"
    title_zh = "口袋工具"
    title_en = "Toolbox"
    icon = "toolbox"

    MODES = [("base", "进制", "Base"), ("rng", "随机", "RNG"), ("snake", "贪吃蛇", "Snake")]

    def __init__(self, ctx):
        super().__init__(ctx)
        self.mode = 0
        self.value = 42
        self.dice = 6
        self.coin = "HEADS"
        # Snake state
        self.grid_w = 28
        self.grid_h = 10
        self._reset_snake()
        self._acc = 0.0

    def _reset_snake(self):
        self.snake = [(6, 5), (5, 5), (4, 5)]
        self.dir = (1, 0)
        self.food = (18, 5)
        self.score = 0
        self.game_over = False

    def on_tick(self, dt: float):
        if self.mode != 2 or self.game_over:
            return
        self._acc += dt
        if self._acc < 0.16:
            return
        self._acc = 0.0
        hx, hy = self.snake[0]
        dx, dy = self.dir
        nx, ny = (hx + dx) % self.grid_w, (hy + dy) % self.grid_h
        if (nx, ny) in self.snake:
            self.game_over = True
            return
        self.snake.insert(0, (nx, ny))
        if (nx, ny) == self.food:
            self.score += 1
            while True:
                p = (random.randint(0, self.grid_w - 1), random.randint(0, self.grid_h - 1))
                if p not in self.snake:
                    self.food = p
                    break
        else:
            self.snake.pop()

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            self.ctx.go("launcher")
            return True
        if ev.name == "TAB":
            self.mode = (self.mode + 1) % len(self.MODES)
            return True
        if self.mode == 0:
            if ev.name == "UP":
                self.value = min(65535, self.value + 1)
                return True
            if ev.name == "DOWN":
                self.value = max(0, self.value - 1)
                return True
            if ev.name == "RIGHT":
                self.value = min(65535, self.value + 16)
                return True
            if ev.name == "LEFT":
                self.value = max(0, self.value - 16)
                return True
        elif self.mode == 1:
            if ev.name == "OK":
                self.dice = random.randint(1, 6)
                self.coin = random.choice(["HEADS", "TAILS"])
                return True
        else:
            if ev.name == "UP" and self.dir != (0, 1):
                self.dir = (0, -1)
            elif ev.name == "DOWN" and self.dir != (0, -1):
                self.dir = (0, 1)
            elif ev.name == "LEFT" and self.dir != (1, 0):
                self.dir = (-1, 0)
            elif ev.name == "RIGHT" and self.dir != (-1, 0):
                self.dir = (1, 0)
            elif ev.name == "OK" and self.game_over:
                self._reset_snake()
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        ft = get_font(9, bold=True)
        fm = get_font(10, mono=True)

        tw = 96
        for i, (_, lzh, len_) in enumerate(self.MODES):
            x0 = 10 + i * (tw + 6)
            sel = i == self.mode
            card(draw, (x0, BODY_TOP + 5, x0 + tw, BODY_TOP + 22), t, selected=sel, radius=4)
            lbl = self.ctx.tr(lzh, len_)
            lw = int(draw.textlength(lbl, font=ft))
            draw.text((x0 + (tw - lw) // 2, BODY_TOP + 7), lbl, font=ft, fill=t.accent if sel else t.text_dim)

        card(draw, (10, BODY_TOP + 27, WIDTH - 10, BODY_BOTTOM - 5), t, radius=6)
        if self.mode == 0:
            draw.text((22, BODY_TOP + 36), f"DEC  : {self.value}", font=get_font(13, bold=True, mono=True), fill=t.accent)
            draw.text((22, BODY_TOP + 59), f"HEX  : 0x{self.value:04X}", font=fm, fill=t.text)
            draw.text((22, BODY_TOP + 76), f"OCT  : 0o{self.value:06o}", font=fm, fill=t.text_dim)
            draw.text((22, BODY_TOP + 93), f"BIN  : {self.value:016b}", font=fm, fill=t.ok)
        elif self.mode == 1:
            draw.text((34, BODY_TOP + 46), self.ctx.tr("骰子", "DICE"), font=ft, fill=t.text_dim)
            card(draw, (34, BODY_TOP + 62, 110, BODY_BOTTOM - 16), t, selected=True, radius=8)
            draw.text((62, BODY_TOP + 68), str(self.dice), font=get_font(26, bold=True, mono=True), fill=t.accent)

            draw.text((160, BODY_TOP + 46), self.ctx.tr("硬币", "COIN"), font=ft, fill=t.text_dim)
            card(draw, (160, BODY_TOP + 62, 286, BODY_BOTTOM - 16), t, selected=True, radius=8)
            draw.text((186, BODY_TOP + 75), self.coin, font=get_font(16, bold=True, mono=True), fill=t.ok)
        else:
            ox, oy, cell = 20, BODY_TOP + 36, 9
            draw.rectangle((ox - 1, oy - 1, ox + self.grid_w * cell + 1, oy + self.grid_h * cell + 1), outline=t.border, fill=t.bg)
            for i, (sx, sy) in enumerate(self.snake):
                col = t.accent if i == 0 else t.accent_dim
                draw.rounded_rectangle((ox + sx * cell, oy + sy * cell, ox + sx * cell + cell - 2, oy + sy * cell + cell - 2), radius=2, fill=col)
            fx, fy = self.food
            draw.ellipse((ox + fx * cell, oy + fy * cell, ox + fx * cell + cell - 2, oy + fy * cell + cell - 2), fill=t.warn)
            draw.text((224, BODY_TOP + 28), f"SCORE {self.score}", font=get_font(8, bold=True, mono=True), fill=t.text)
            if self.game_over:
                draw.text((112, BODY_TOP + 72), "GAME OVER (OK)", font=ft, fill=t.err)

        draw_footer(draw, t, [
            ("TAB", self.ctx.tr("切换工具", "Switch")),
            ("↑↓←→", self.ctx.tr("操作", "Control")),
            ("OK", self.ctx.tr("确定", "Action")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
