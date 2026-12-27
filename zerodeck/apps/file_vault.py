"""Keyboard-driven File Vault browser with favorites & text preview."""

import os
from typing import List
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, text_trunc


def _fmt_size(n: int) -> str:
    if n < 1024:
        return f"{n}B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f}K"
    return f"{n / (1024 * 1024):.1f}M"


class FileVaultApp(BaseApp):
    app_id = "file_vault"
    title_zh = "档案管理"
    title_en = "FileVault"
    icon = "vault"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.cwd = ctx.vault_dir
        self.entries: List[str] = []
        self.idx = 0
        self.scroll = 0
        self.preview_lines: List[str] = []
        self.preview_title = ""

    def _reload(self):
        self.entries = []
        if os.path.isdir(self.cwd):
            items = sorted(os.listdir(self.cwd), key=lambda x: (not os.path.isdir(os.path.join(self.cwd, x)), x.lower()))
            self.entries = items
        self.idx = 0
        self.scroll = 0

    def on_enter(self):
        self.preview_lines = []
        self.cwd = self.ctx.vault_dir
        self._reload()

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            if self.preview_lines:
                self.preview_lines = []
            elif os.path.abspath(self.cwd) != os.path.abspath(self.ctx.vault_dir):
                self.cwd = os.path.dirname(self.cwd)
                self._reload()
            else:
                self.ctx.go("launcher")
            return True
        if self.preview_lines:
            return False
        if ev.name == "UP" and self.entries:
            self.idx = max(0, self.idx - 1)
            if self.idx < self.scroll:
                self.scroll = self.idx
            return True
        if ev.name == "DOWN" and self.entries:
            self.idx = min(len(self.entries) - 1, self.idx + 1)
            if self.idx >= self.scroll + 5:
                self.scroll = self.idx - 4
            return True
        if ev.name == "OK" and self.entries:
            name = self.entries[self.idx]
            full = os.path.join(self.cwd, name)
            if os.path.isdir(full):
                self.cwd = full
                self._reload()
            else:
                self.preview_title = name
                try:
                    with open(full, "r", encoding="utf-8", errors="replace") as f:
                        self.preview_lines = [l.rstrip("\n") for l in f.readlines()[:9]]
                except Exception as e:
                    self.preview_lines = [f"Error: {e}"]
            return True
        if ev.name == "TAB" and self.entries:
            name = self.entries[self.idx]
            favs = self.ctx.config.favorites
            if name in favs:
                favs.remove(name)
                self.ctx.toast(self.ctx.tr("已取消收藏", "Removed favorite"))
            else:
                favs.append(name)
                self.ctx.toast(self.ctx.tr("已加入收藏", "Added favorite"))
            self.ctx.config.save()
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fm = get_font(9, mono=True)
        fb = get_font(9, bold=True)

        if self.preview_lines:
            card(draw, (8, BODY_TOP + 5, WIDTH - 8, BODY_BOTTOM - 5), t, selected=True, radius=6)
            draw.text((14, BODY_TOP + 9), text_trunc(draw, self.preview_title, fb, 280), font=fb, fill=t.accent)
            draw.line([(12, BODY_TOP + 24), (WIDTH - 12, BODY_TOP + 24)], fill=t.border)
            for i, line in enumerate(self.preview_lines[:8]):
                draw.text((14, BODY_TOP + 28 + i * 12), text_trunc(draw, line, fm, 290), font=fm, fill=t.text_dim)
            draw_footer(draw, t, [("ESC", self.ctx.tr("关闭预览", "Close"))])
            return

        rel = os.path.relpath(self.cwd, self.ctx.vault_dir)
        path_lbl = "/vault" if rel == "." else f"/vault/{rel.replace(os.sep, '/')}"
        card(draw, (8, BODY_TOP + 4, WIDTH - 8, BODY_TOP + 21), t, radius=4)
        draw.text((14, BODY_TOP + 6), text_trunc(draw, path_lbl, fm, 240), font=fm, fill=t.accent)
        draw.text((WIDTH - 52, BODY_TOP + 6), f"{len(self.entries)} items", font=fm, fill=t.text_mute)

        vis = self.entries[self.scroll : self.scroll + 5]
        for i, name in enumerate(vis):
            real_i = self.scroll + i
            sel = real_i == self.idx
            y0 = BODY_TOP + 26 + i * 20
            full = os.path.join(self.cwd, name)
            is_dir = os.path.isdir(full)
            is_fav = name in self.ctx.config.favorites
            card(draw, (8, y0, WIDTH - 8, y0 + 18), t, selected=sel, radius=4)
            tag = "DIR" if is_dir else ("★" if is_fav else "F")
            tag_font = get_font(9) if is_fav and not is_dir else fm
            draw.text((14, y0 + (2 if is_fav and not is_dir else 3)), tag, font=tag_font, fill=t.warn if is_fav else (t.accent if is_dir else t.text_mute))
            draw.text((38, y0 + 3), text_trunc(draw, name, fb, 210), font=fb, fill=t.text if sel else t.text_dim)
            sz = "<DIR>" if is_dir else _fmt_size(os.path.getsize(full))
            draw.text((WIDTH - 48, y0 + 3), sz, font=fm, fill=t.text_mute)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Move")),
            ("OK", self.ctx.tr("打开", "Open")),
            ("TAB", self.ctx.tr("收藏", "Star")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
