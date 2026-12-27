"""Base classes and shared context for ZeroDeck apps."""

from dataclasses import dataclass
from typing import Callable, Optional
from PIL import Image, ImageDraw
from .config import Config
from .theme import Theme, get_theme


@dataclass
class KeyEvent:
    name: str  # UP, DOWN, LEFT, RIGHT, OK, BACK, TAB, CHAR, NUM, F1..F4
    char: str = ""
    raw: str = ""


class AppContext:
    def __init__(self, config: Config, vault_dir: str, navigate: Callable[[str], None], toast: Callable[[str], None]):
        self.config = config
        self.vault_dir = vault_dir
        self._navigate = navigate
        self._toast = toast
        self.tick = 0
        self.frame_time = 0.0

    @property
    def theme(self) -> Theme:
        return get_theme(self.config.theme)

    @property
    def is_zh(self) -> bool:
        return self.config.lang == "zh"

    def tr(self, zh: str, en: str) -> str:
        return zh if self.is_zh else en

    def go(self, app_id: str) -> None:
        self._navigate(app_id)

    def toast(self, msg: str) -> None:
        self._toast(msg)


class BaseApp:
    app_id: str = "base"
    title_zh: str = "应用"
    title_en: str = "App"
    icon: str = "apps"

    def __init__(self, ctx: AppContext):
        self.ctx = ctx

    @property
    def title(self) -> str:
        return self.ctx.tr(self.title_zh, self.title_en)

    def on_enter(self) -> None:
        pass

    def on_tick(self, dt: float) -> None:
        pass

    def on_key(self, ev: KeyEvent) -> bool:
        """Return True if handled."""
        return False

    def render(self, img: Image.Image, draw: ImageDraw.ImageDraw) -> None:
        raise NotImplementedError
