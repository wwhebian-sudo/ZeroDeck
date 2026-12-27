"""Safe .sub / .ir / .nfc file parser & pulse analyzer (no RF jamming/replay)."""

import os
from typing import Dict, List
from PIL import Image, ImageDraw
from ..app_base import BaseApp, KeyEvent
from ..fonts import get_font
from ..gfx import BODY_BOTTOM, BODY_TOP, WIDTH, card, draw_footer, text_trunc


def _parse_signal_file(path: str) -> Dict:
    meta = {"name": os.path.basename(path), "ext": os.path.splitext(path)[1].lower(), "fields": {}, "raw_pulses": []}
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if ":" in line:
                    k, v = line.split(":", 1)
                    k, v = k.strip(), v.strip()
                    if k == "RAW_Data":
                        for tok in v.split():
                            try:
                                meta["raw_pulses"].append(int(tok))
                            except ValueError:
                                pass
                    else:
                        meta["fields"][k] = v
    except Exception:
        pass
    return meta


class SignalLabApp(BaseApp):
    app_id = "signal_lab"
    title_zh = "信号实验室"
    title_en = "SignalLab"
    icon = "signal"

    def __init__(self, ctx):
        super().__init__(ctx)
        self.files: List[str] = []
        self.idx = 0
        self.selected = None

    def on_enter(self):
        self.files = []
        if os.path.isdir(self.ctx.vault_dir):
            for fn in sorted(os.listdir(self.ctx.vault_dir)):
                if fn.lower().endswith((".sub", ".ir", ".nfc")):
                    self.files.append(os.path.join(self.ctx.vault_dir, fn))
        self.idx = 0
        self.selected = None

    def on_key(self, ev: KeyEvent) -> bool:
        if ev.name == "BACK":
            if self.selected is not None:
                self.selected = None
            else:
                self.ctx.go("launcher")
            return True
        if ev.name == "UP" and self.files and self.selected is None:
            self.idx = (self.idx - 1) % len(self.files)
            return True
        if ev.name == "DOWN" and self.files and self.selected is None:
            self.idx = (self.idx + 1) % len(self.files)
            return True
        if ev.name == "OK" and self.files:
            if self.selected is None:
                self.selected = _parse_signal_file(self.files[self.idx])
            else:
                self.selected = None
            return True
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw):
        t = self.ctx.theme
        fm = get_font(9, mono=True)
        fb = get_font(10, bold=True)

        if self.selected is not None:
            s = self.selected
            card(draw, (8, BODY_TOP + 5, WIDTH - 8, BODY_BOTTOM - 5), t, selected=True, radius=6)
            draw.text((16, BODY_TOP + 10), text_trunc(draw, s["name"], fb, 210), font=fb, fill=t.accent)
            draw.text((WIDTH - 86, BODY_TOP + 11), "READ-ONLY", font=get_font(8, bold=True), fill=t.ok)

            # Metadata key/values
            keys = ["Filetype", "Frequency", "Preset", "Protocol", "Bit", "Key", "Device type", "UID", "data"]
            shown = []
            for k in keys:
                if k in s["fields"]:
                    shown.append((k, s["fields"][k]))
            if not shown:
                shown = list(s["fields"].items())[:5]
            for i, (k, v) in enumerate(shown[:4]):
                y = BODY_TOP + 28 + i * 14
                dk = "Type" if k == "Device type" else k
                draw.text((16, y), f"{dk[:10]:10s}:", font=fm, fill=t.text_mute)
                draw.text((92, y), text_trunc(draw, v, fm, 206), font=fm, fill=t.text)

            # Pulse waveform preview if RAW_Data present or decorative decoded bar
            wy0 = BODY_TOP + 88
            wy1 = BODY_BOTTOM - 12
            draw.rectangle((16, wy0, WIDTH - 16, wy1), fill=t.bg, outline=t.border)
            pulses = s["raw_pulses"] or [320, -320, 640, -320, 320, -640, 320, -320, 960, -320, 320, -320, 640, -640]
            mid = (wy0 + wy1) // 2
            x = 20
            scale = 0.032
            prev_y = mid
            for p in pulses[:40]:
                w = max(3, min(18, int(abs(p) * scale)))
                y = wy0 + 5 if p > 0 else wy1 - 5
                draw.line([(x, prev_y), (x, y)], fill=t.accent, width=1)
                draw.line([(x, y), (x + w, y)], fill=t.accent, width=1)
                prev_y = y
                x += w
                if x > WIDTH - 20:
                    break
        else:
            card(draw, (8, BODY_TOP + 4, WIDTH - 8, BODY_TOP + 22), t, radius=4)
            draw.text((14, BODY_TOP + 7), self.ctx.tr("只读信号分析器 (.sub / .ir / .nfc)", "Read-only Analyzer (.sub/.ir/.nfc)"), font=fm, fill=t.accent)
            if not self.files:
                draw.text((20, BODY_TOP + 54), self.ctx.tr("vault 目录中暂无信号文件", "No signal files in vault/"), font=fb, fill=t.text_dim)
            else:
                for i, path in enumerate(self.files[:4]):
                    sel = i == self.idx
                    y0 = BODY_TOP + 28 + i * 24
                    card(draw, (8, y0, WIDTH - 8, y0 + 21), t, selected=sel, radius=4)
                    ext = os.path.splitext(path)[1].upper().lstrip(".")
                    draw.rounded_rectangle((14, y0 + 4, 46, y0 + 17), radius=3, fill=t.accent_soft, outline=t.accent_dim)
                    draw.text((19, y0 + 5), ext[:4], font=get_font(8, bold=True), fill=t.accent)
                    draw.text((54, y0 + 4), os.path.basename(path), font=fb, fill=t.text if sel else t.text_dim)

        draw_footer(draw, t, [
            ("↑↓", self.ctx.tr("选择", "Select")),
            ("OK", self.ctx.tr("解析/返回", "Analyze")),
            ("ESC", self.ctx.tr("返回", "Back")),
        ])
