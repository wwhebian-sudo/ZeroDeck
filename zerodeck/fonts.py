"""Cross-platform CJK & monospace font loader for ZeroDeck."""

import os
from functools import lru_cache
from typing import Optional
from PIL import ImageFont

_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

UI_FONT_CANDIDATES = [
    # Bundled optional font (if user copies one into assets/fonts/)
    os.path.join(_BASE_DIR, "assets", "fonts", "cjk-sc.ttf"),
    # Linux (CardputerZero / Raspberry Pi OS / Debian)
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    # Windows
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\segoeui.ttf",
    # macOS
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
]

UI_BOLD_CANDIDATES = [
    # Windows
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    # Linux
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    os.path.join(_BASE_DIR, "assets", "fonts", "cjk-sc.ttf"),
]

MONO_CANDIDATES = [
    # Windows
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\lucon.ttf",
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansMono-Regular.ttf",
    # macOS
    "/System/Library/Fonts/Menlo.ttc",
]


def _find_first(candidates) -> Optional[str]:
    for path in candidates:
        if path and os.path.exists(path):
            return path
    return None


UI_FONT_PATH = _find_first(UI_FONT_CANDIDATES)
UI_BOLD_PATH = _find_first(UI_BOLD_CANDIDATES) or UI_FONT_PATH
MONO_FONT_PATH = _find_first(MONO_CANDIDATES) or UI_FONT_PATH


@lru_cache(maxsize=64)
def get_font(size: int = 11, bold: bool = False, mono: bool = False):
    if mono:
        path = MONO_FONT_PATH
    elif bold:
        path = UI_BOLD_PATH
    else:
        path = UI_FONT_PATH
    if path:
        try:
            return ImageFont.truetype(path, size=size)
        except Exception:
            pass
    return ImageFont.load_default()
