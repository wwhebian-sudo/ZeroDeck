#!/usr/bin/env python3
"""ZeroDeck entry point for desktop preview and M5Stack CardputerZero Linux."""

import argparse
import datetime
import os
import sys
import time
from typing import Dict

from PIL import Image, ImageTk

from zerodeck.app_base import AppContext, KeyEvent
from zerodeck.apps import ALL_APP_CLASSES
from zerodeck.config import Config
from zerodeck.gfx import HEIGHT, WIDTH, draw_status_bar, draw_toast, make_canvas
from zerodeck.sysinfo import get_system_stats

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VAULT_DIR = os.path.join(BASE_DIR, "vault")


class ZeroDeckEngine:
    def __init__(self, theme_override: str = ""):
        self.config = Config.load()
        if theme_override:
            self.config.theme = theme_override
        self._toast_msg = ""
        self._toast_until = 0.0
        self.ctx = AppContext(self.config, VAULT_DIR, self.navigate, self.toast)
        self.apps: Dict[str, object] = {cls.app_id: cls(self.ctx) for cls in ALL_APP_CLASSES}
        self.current_id = "dashboard"
        self.stats_cache = get_system_stats()
        self._stats_timer = 0.0
        self.apps[self.current_id].on_enter()

    def navigate(self, app_id: str) -> None:
        if app_id in self.apps:
            self.current_id = app_id
            self.apps[app_id].on_enter()

    def toast(self, msg: str, duration: float = 1.8) -> None:
        self._toast_msg = msg
        self._toast_until = time.time() + duration

    def handle_key(self, ev: KeyEvent) -> None:
        app = self.apps[self.current_id]
        handled = app.on_key(ev)
        if not handled and ev.name == "BACK" and self.current_id != "dashboard":
            self.navigate("dashboard")

    def step(self, dt: float) -> Image.Image:
        self.ctx.frame_time += dt
        self.ctx.tick += 1
        self._stats_timer += dt
        if self._stats_timer >= 3.0:
            self._stats_timer = 0.0
            self.stats_cache = get_system_stats()

        app = self.apps[self.current_id]
        app.on_tick(dt)

        theme = self.ctx.theme
        img, draw = make_canvas(theme)
        now = datetime.datetime.now()
        fmt = "%H:%M" if self.config.clock_24h else "%I:%M"
        badge = "DEMO" if self.stats_cache.get("is_demo") else None
        draw_status_bar(
            draw,
            theme,
            app.title,
            now.strftime(fmt),
            battery_pct=self.stats_cache.get("battery_pct", 86),
            wifi_ok=self.stats_cache.get("wifi_ok", True),
            badge=badge if self.current_id == "dashboard" else None,
        )
        app.render(img, draw)
        if self._toast_msg and time.time() < self._toast_until:
            draw_toast(draw, theme, self._toast_msg)
        return img


def map_tk_key(event) -> KeyEvent:
    sym = event.keysym
    ch = event.char or ""
    if sym in ("Up", "w", "W", "k", "K", "f", "F"):
        return KeyEvent("UP", ch, sym)
    if sym in ("Down", "s", "S", "j", "J", "x", "X"):
        return KeyEvent("DOWN", ch, sym)
    if sym in ("Left", "a", "A", "h", "H", "z", "Z"):
        return KeyEvent("LEFT", ch, sym)
    if sym in ("Right", "d", "D", "l", "L", "c", "C"):
        return KeyEvent("RIGHT", ch, sym)
    if sym in ("Return", "space", "KP_Enter"):
        return KeyEvent("OK", ch, sym)
    if sym in ("Escape", "BackSpace", "q", "Q"):
        return KeyEvent("BACK", ch, sym)
    if sym in ("Tab",):
        return KeyEvent("TAB", ch, sym)
    if ch.isdigit() and len(ch) == 1:
        return KeyEvent("NUM", ch, sym)
    if ch and ch.isprintable():
        return KeyEvent("CHAR", ch, sym)
    return KeyEvent("OTHER", ch, sym)


def render_screenshots(out_dir: str, theme: str = "teal") -> None:
    os.makedirs(out_dir, exist_ok=True)
    eng = ZeroDeckEngine(theme_override=theme)
    eng.ctx.frame_time = 1.4

    shots = [
        ("01_dashboard.png", "dashboard", []),
        ("02_launcher.png", "launcher", []),
        ("03_chrono.png", "chrono", []),
        ("04_net_radar.png", "net_radar", []),
        ("05_ble_radar.png", "ble_radar", []),
        ("06_signal_lab.png", "signal_lab", [KeyEvent("OK")]),
        ("07_file_vault.png", "file_vault", []),
        ("08_hw_diag.png", "hw_diag", []),
        ("09_macro_lab.png", "macro_lab", []),
        ("10_toolbox_snake.png", "toolbox", [KeyEvent("TAB"), KeyEvent("TAB")]),
        ("11_settings.png", "settings", []),
    ]
    for fname, aid, keys in shots:
        eng.navigate(aid)
        for k in keys:
            eng.handle_key(k)
        img = eng.step(0.05)
        scaled = img.resize((WIDTH * 3, HEIGHT * 3), Image.NEAREST)
        path = os.path.join(out_dir, fname)
        scaled.save(path)
        print("Saved:", path)

    # Also save an amber theme preview of dashboard
    eng2 = ZeroDeckEngine(theme_override="amber")
    eng2.ctx.frame_time = 2.6
    eng2.navigate("dashboard")
    img2 = eng2.step(0.05).resize((WIDTH * 3, HEIGHT * 3), Image.NEAREST)
    path2 = os.path.join(out_dir, "12_dashboard_amber.png")
    img2.save(path2)
    print("Saved:", path2)


def run_gui(scale: int = 3, fullscreen: bool = False, theme: str = "") -> None:
    import tkinter as tk

    eng = ZeroDeckEngine(theme_override=theme)
    root = tk.Tk()
    root.title("ZeroDeck — CardputerZero Multi-Tool")
    root.configure(bg="#090E13")

    if fullscreen:
        root.attributes("-fullscreen", True)
        root.config(cursor="none")
        disp_w, disp_h = WIDTH, HEIGHT
    else:
        disp_w, disp_h = WIDTH * scale, HEIGHT * scale
        root.geometry(f"{disp_w}x{disp_h}")
        root.resizable(False, False)

    label = tk.Label(root, bd=0, highlightthickness=0, bg="#090E13")
    label.pack(expand=True, fill="both")

    def on_key(event):
        if event.keysym == "F11":
            root.attributes("-fullscreen", not root.attributes("-fullscreen"))
            return
        if event.keysym == "F12":
            root.destroy()
            return
        eng.handle_key(map_tk_key(event))

    root.bind("<Key>", on_key)

    state = {"last": time.time(), "photo": None}

    def loop():
        now = time.time()
        dt = min(0.1, max(0.01, now - state["last"]))
        state["last"] = now
        img = eng.step(dt)
        if not fullscreen and scale != 1:
            img = img.resize((disp_w, disp_h), Image.NEAREST)
        photo = ImageTk.PhotoImage(img)
        state["photo"] = photo
        label.configure(image=photo)
        root.after(33, loop)

    loop()
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description="ZeroDeck for M5Stack CardputerZero")
    parser.add_argument("--scale", type=int, default=3, help="Desktop preview pixel scale (default: 3)")
    parser.add_argument("--fullscreen", action="store_true", help="Run fullscreen at native 320x170 on CardputerZero")
    parser.add_argument("--fb", action="store_true", help="Use native Linux /dev/fb0 + evdev backend (no X11/Wayland)")
    parser.add_argument("--fb-dev", type=str, default="/dev/fb0", help="Framebuffer device path (default: /dev/fb0)")
    parser.add_argument("--theme", type=str, default="", help="Initial theme: teal|indigo|amber|mint")
    parser.add_argument("--screenshot", type=str, default="", help="Render all app screenshots to directory and exit")
    args = parser.parse_args()

    if args.screenshot:
        render_screenshots(args.screenshot, theme=args.theme or "teal")
        sys.exit(0)
    if args.fb or (
        sys.platform.startswith("linux")
        and not os.environ.get("DISPLAY")
        and not os.environ.get("WAYLAND_DISPLAY")
        and os.path.exists(args.fb_dev)
    ):
        from zerodeck.fb_backend import run_fb
        eng = ZeroDeckEngine(theme_override=args.theme)
        run_fb(eng, fb_path=args.fb_dev)
        return
    run_gui(scale=max(1, args.scale), fullscreen=args.fullscreen, theme=args.theme)


if __name__ == "__main__":
    main()
