"""Safe DuckyScript syntax checker & local script runner (no malicious HID injection)."""

import os
import subprocess
import sys
from typing import List
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, text_trunc


class MacroLabApp(BaseApp):
    app_id = "macro_lab"
    title_zh = "宏与脚本"
    title_en = "MacroLab"
    icon = "macro"

    VALID_DUCKY = {"REM", "DELAY", "STRING", "ENTER", "TAB", "ESC", "ESCAPE", "GUI", "WINDOWS", "CTRL", "ALT", "SHIFT", "REPEAT"}

    def __init__(self, ctx):
        super().__init__(ctx)
        self.items: List[str] = []
        self.idx = 0
        self.output: List[str] = []
        self.out_title = ""

    def on_enter(self):
        self.items = []
        self.output = []
        # Check macro txt files in vault/
        if os.path.isdir(self.ctx.vault_dir):
            for fn in sorted(os.listdir(self.ctx.vault_dir)):
                if fn.lower().endswith((".txt", ".ds")):
                    self.items.append(os.path.join(self.ctx.vault_dir, fn))
        # Check scripts in vault/scripts/
        sdir = os.path.join(self.ctx.vault_dir, "scripts")
        if os.path.isdir(sdir):
            for fn in sorted(os.listdir(sdir)):
                if fn.lower().endswith((".py", ".sh")):
                    self.items.append(os.path.join(sdir, fn))
        self.idx = 0

    def _run_or_lint(self, path: str):
        name = os.path.basename(path)
        self.out_title = name
        if path.lower().endswith((".txt", ".ds")):
            issues = []
            lines = 0
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    for i, raw in enumerate(f, 1):
                        s = raw.strip()
                        if not s:
                            continue
                        lines += 1
                        cmd = s.split()[0].upper()
                        if cmd not in self.VALID_DUCKY:
                            issues.append(f"L{i}: unknown '{cmd}'")
                self.output = [f"Linted {lines} lines (dry-run)", "No HID injection executed."]
                if issues:
                    self.output.extend(issues[:4])
                else:
                    self.output.append("OK: Syntax looks clean!")
            except Exception as e:
                self.output = [f"Error: {e}"]
        elif path.lower().endswith(".py"):
            try:
                out = subprocess.check_output([sys.executable, path], stderr=subprocess.STDOUT, timeout=3.0)
                self.output = out.decode("utf-8", errors="replace").splitlines()[:6] or ["(no output)"]
            except Exception as e:
                self.output = [f"Run error: {e}"]
        else:
            self.output = ["Shell scripts run on CardputerZero Linux."]

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            if self.output:
                self.output = []
            else:
                self.ctx.go("launcher")
            return True
        if self.output:
            return False
        if ev.name == "UP" and self.items:
            self.idx = (self.idx - 1) % len(self.items)
            return True
        if ev.name == "DOWN" and self.items:
            self.idx = (self.idx + 1) % len(self.items)
            return True
        if ev.name == "OK" and self.items:
            self._run_or_lint(self.items[self.idx])
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fm = get_font(9, mono=True)
        fb = get_font(9, bold=True)

        if self.output:
            card(draw, (8, BODY_TOP + 5, WIDTH - 8, BODY_BOTTOM - 5), t, selected=True, radius=6)
            draw.text((14, BODY_TOP + 10), f"OUTPUT · {self.out_title}", font=fb, fill=t.accent)
            draw.line([(12, BODY_TOP + 25), (WIDTH - 12, BODY_TOP + 25)], fill=t.border)
            for i, line in enumerate(self.output[:6]):
                draw.text((14, BODY_TOP + 31 + i * 14), text_trunc(draw, line, fm, 290), font=fm, fill=t.text_dim)
            draw_footer(draw, t, [("ESC", self.ctx.tr("返回", "Back"))])
            return

        card(draw, (8, BODY_TOP + 4, WIDTH - 8, BODY_TOP + 22), t, radius=4)
        draw.text((14, BODY_TOP + 6), self.ctx.tr("安全模式：语法校验 / 本地脚本执行", "Safe Mode: Dry-run Lint / Scripts"), font=get_font(9), fill=t.accent)

        for i, path in enumerate(self.items[:5]):
            sel = i == self.idx
            y0 = BODY_TOP + 27 + i * 21
            card(draw, (8, y0, WIDTH - 8, y0 + 19), t, selected=sel, radius=4)
            is_py = path.endswith(".py")
            tag = "PY" if is_py else "LINT"
            draw.text((14, y0 + 3), tag, font=fm, fill=t.ok if is_py else t.warn)
            draw.text((52, y0 + 3), os.path.basename(path), font=fb, fill=t.text if sel else t.text_dim)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Select")),
            ("OK", self.ctx.tr("运行/校验", "Run/Lint")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
