"""Original color themes for ZeroDeck (no Flipper orange palette)."""

from dataclasses import dataclass
from typing import Dict, List, Tuple

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


@dataclass(frozen=True)
class Theme:
    id: str
    name_zh: str
    name_en: str
    bg: RGB
    bg_alt: RGB
    panel: RGB
    panel_hi: RGB
    border: RGB
    border_hi: RGB
    accent: RGB
    accent_dim: RGB
    accent_soft: RGB
    text: RGB
    text_dim: RGB
    text_mute: RGB
    ok: RGB
    warn: RGB
    err: RGB
    bar_bg: RGB


THEMES: Dict[str, Theme] = {
    "teal": Theme(
        id="teal",
        name_zh="青锋",
        name_en="Teal Ops",
        bg=(9, 14, 19),
        bg_alt=(13, 21, 28),
        panel=(17, 27, 36),
        panel_hi=(23, 39, 51),
        border=(34, 56, 70),
        border_hi=(32, 216, 196),
        accent=(32, 216, 196),
        accent_dim=(17, 122, 114),
        accent_soft=(20, 62, 66),
        text=(235, 246, 248),
        text_dim=(154, 178, 188),
        text_mute=(92, 116, 128),
        ok=(64, 220, 148),
        warn=(245, 190, 72),
        err=(240, 96, 108),
        bar_bg=(22, 34, 44),
    ),
    "indigo": Theme(
        id="indigo",
        name_zh="星夜",
        name_en="Indigo",
        bg=(11, 13, 24),
        bg_alt=(16, 19, 35),
        panel=(22, 26, 46),
        panel_hi=(32, 38, 66),
        border=(46, 54, 88),
        border_hi=(116, 146, 255),
        accent=(116, 146, 255),
        accent_dim=(64, 82, 170),
        accent_soft=(34, 42, 86),
        text=(238, 241, 255),
        text_dim=(162, 170, 206),
        text_mute=(98, 108, 148),
        ok=(88, 224, 188),
        warn=(250, 194, 92),
        err=(250, 104, 134),
        bar_bg=(28, 34, 58),
    ),
    "amber": Theme(
        id="amber",
        name_zh="琥珀",
        name_en="Amber CRT",
        bg=(16, 13, 10),
        bg_alt=(22, 18, 13),
        panel=(30, 24, 18),
        panel_hi=(44, 35, 24),
        border=(68, 53, 35),
        border_hi=(246, 178, 58),
        accent=(246, 178, 58),
        accent_dim=(150, 102, 26),
        accent_soft=(66, 48, 20),
        text=(252, 244, 228),
        text_dim=(192, 174, 144),
        text_mute=(122, 108, 86),
        ok=(142, 218, 118),
        warn=(252, 204, 72),
        err=(242, 104, 84),
        bar_bg=(40, 32, 22),
    ),
    "mint": Theme(
        id="mint",
        name_zh="霜绿",
        name_en="Mint Slate",
        bg=(11, 16, 14),
        bg_alt=(15, 22, 19),
        panel=(20, 30, 25),
        panel_hi=(28, 44, 36),
        border=(42, 66, 54),
        border_hi=(94, 218, 146),
        accent=(94, 218, 146),
        accent_dim=(44, 128, 82),
        accent_soft=(24, 62, 42),
        text=(234, 246, 239),
        text_dim=(152, 182, 164),
        text_mute=(92, 118, 104),
        ok=(106, 232, 162),
        warn=(238, 198, 86),
        err=(242, 104, 112),
        bar_bg=(26, 38, 32),
    ),
}

THEME_ORDER: List[str] = ["teal", "indigo", "amber", "mint"]


def get_theme(theme_id: str) -> Theme:
    return THEMES.get(theme_id, THEMES["teal"])
