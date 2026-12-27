"""Native Linux /dev/fb0 (RGB565) + evdev keyboard backend for CardputerZero.

Requires no X11, Wayland, or Tkinter — draws ZeroDeck's 320x170 canvas straight
to panel-mipi-dbid (/dev/fb0) and reads tca8418c directly from /dev/input/event*.
"""

import array
import fcntl
import mmap
import os
import re
import select
import signal
import struct
import time
from typing import List, Optional

from PIL import Image

from .app_base import KeyEvent
from .gfx import HEIGHT, WIDTH

# Linux input event codes (linux/input-event-codes.h)
EV_KEY = 1
KEY_MAP = {
    1: ("BACK", ""),        # ESC
    14: ("BACK", ""),       # BACKSPACE
    15: ("TAB", ""),        # TAB
    28: ("OK", ""),         # ENTER
    96: ("OK", ""),         # KPENTER
    57: ("OK", " "),        # SPACE
    103: ("UP", ""),        # Fn+F (standard KEY_UP)
    108: ("DOWN", ""),      # Fn+X (standard KEY_DOWN)
    105: ("LEFT", ""),      # Fn+Z (standard KEY_LEFT)
    106: ("RIGHT", ""),     # Fn+C (standard KEY_RIGHT)
    # CardputerZero 46-key bare arrow keys (no Fn needed!)
    33: ("UP", "f"),        # F / Up arrow
    45: ("DOWN", "x"),      # X / Down arrow
    44: ("LEFT", "z"),      # Z / Left arrow
    46: ("RIGHT", "c"),     # C / Right arrow
    # WASD / HJKL / Shortcuts (USB keyboard friendly)
    17: ("UP", "w"),        # W
    31: ("DOWN", "s"),      # S
    30: ("LEFT", "a"),      # A
    32: ("RIGHT", "d"),     # D
    37: ("UP", "k"),        # K
    36: ("DOWN", "j"),      # J
    35: ("LEFT", "h"),      # H
    38: ("RIGHT", "l"),     # L
    16: ("BACK", "q"),      # Q
    19: ("CHAR", "r"),      # R
    # Digits 1..9, 0
    2: ("NUM", "1"),
    3: ("NUM", "2"),
    4: ("NUM", "3"),
    5: ("NUM", "4"),
    6: ("NUM", "5"),
    7: ("NUM", "6"),
    8: ("NUM", "7"),
    9: ("NUM", "8"),
    10: ("NUM", "9"),
    11: ("NUM", "0"),
}

_INPUT_EVENT_FMT = "llHHI"  # 64-bit Linux struct input_event (24 bytes)
_INPUT_EVENT_SIZE = struct.calcsize(_INPUT_EVENT_FMT)
_FBIOGET_VSCREENINFO = 0x4600
_FBIOGET_FSCREENINFO = 0x4602


def _rgb_to_rgb565_bytes(img: Image.Image) -> bytes:
    """Fast RGB888 -> little-endian RGB565 conversion for 320x170."""
    if img.size != (WIDTH, HEIGHT):
        img = img.resize((WIDTH, HEIGHT), Image.NEAREST)
    if img.mode != "RGB":
        img = img.convert("RGB")
    raw = img.tobytes()
    out = array.array("H", [0]) * (WIDTH * HEIGHT)
    # Tight loop over raw bytes
    j = 0
    for i in range(0, len(raw), 3):
        out[j] = ((raw[i] & 0xF8) << 8) | ((raw[i + 1] & 0xFC) << 3) | (raw[i + 2] >> 3)
        j += 1
    return out.tobytes()


def find_keyboard_devices() -> List[str]:
    """Find tca8418c (CardputerZero 46-key matrix) and fallback kbd evdev nodes."""
    preferred: List[str] = []
    others: List[str] = []
    try:
        with open("/proc/bus/input/devices", "r", encoding="utf-8", errors="ignore") as f:
            blocks = f.read().split("\n\n")
        for b in blocks:
            if "tca8418" in b.lower() or "cardputer" in b.lower():
                m = re.search(r"event(\d+)", b)
                if m:
                    p = f"/dev/input/event{m.group(1)}"
                    if os.path.exists(p):
                        preferred.append(p)
            elif "kbd" in b.lower() and "hdmi" not in b.lower():
                m = re.search(r"event(\d+)", b)
                if m:
                    p = f"/dev/input/event{m.group(1)}"
                    if os.path.exists(p):
                        others.append(p)
    except Exception:
        pass
    return preferred or others


class FramebufferRunner:
    def __init__(self, fb_path: str = "/dev/fb0"):
        self.fb_path = fb_path
        self.fb_fd: Optional[int] = None
        self.fb_map: Optional[mmap.mmap] = None
        self.kbd_fds: List[int] = []
        self.line_len = WIDTH * 2
        self.bpp = 16
        self.fb_size = WIDTH * HEIGHT * 2
        self.running = True

    def open(self) -> None:
        self.fb_fd = os.open(self.fb_path, os.O_RDWR)
        try:
            v = fcntl.ioctl(self.fb_fd, _FBIOGET_VSCREENINFO, b"\x00" * 160)
            self.bpp = struct.unpack_from("I", v, 24)[0]
            fi = fcntl.ioctl(self.fb_fd, _FBIOGET_FSCREENINFO, b"\x00" * 80)
            self.line_len = struct.unpack_from("I", fi, 48)[0]
            self.fb_size = self.line_len * HEIGHT
        except Exception:
            pass
        try:
            self.fb_map = mmap.mmap(self.fb_fd, self.fb_size, mmap.MAP_SHARED, mmap.PROT_WRITE | mmap.PROT_READ)
        except Exception:
            self.fb_map = None

        for path in find_keyboard_devices():
            try:
                fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
                self.kbd_fds.append(fd)
            except Exception:
                pass

    def close(self) -> None:
        for fd in self.kbd_fds:
            try:
                os.close(fd)
            except Exception:
                pass
        self.kbd_fds.clear()
        if self.fb_map is not None:
            try:
                self.fb_map.close()
            except Exception:
                pass
            self.fb_map = None
        if self.fb_fd is not None:
            try:
                os.close(self.fb_fd)
            except Exception:
                pass
            self.fb_fd = None

    def blit(self, img: Image.Image) -> None:
        data = _rgb_to_rgb565_bytes(img)
        if self.fb_map is not None:
            self.fb_map.seek(0)
            self.fb_map.write(data[: self.fb_size])
        elif self.fb_fd is not None:
            os.lseek(self.fb_fd, 0, os.SEEK_SET)
            os.write(self.fb_fd, data[: self.fb_size])

    def poll_keys(self) -> List[KeyEvent]:
        events: List[KeyEvent] = []
        if not self.kbd_fds:
            return events
        rlist, _, _ = select.select(self.kbd_fds, [], [], 0)
        for fd in rlist:
            try:
                while True:
                    buf = os.read(fd, _INPUT_EVENT_SIZE)
                    if len(buf) < _INPUT_EVENT_SIZE:
                        break
                    _, _, etype, code, value = struct.unpack(_INPUT_EVENT_FMT, buf)
                    if etype == EV_KEY and value in (1, 2):  # press or repeat
                        if code in KEY_MAP:
                            name, ch = KEY_MAP[code]
                            events.append(KeyEvent(name, ch, str(code)))
                        else:
                            events.append(KeyEvent("OTHER", "", str(code)))
            except BlockingIOError:
                pass
            except Exception:
                pass
        return events


def run_fb(engine, fb_path: str = "/dev/fb0", fps: int = 12) -> None:
    runner = FramebufferRunner(fb_path)

    def _stop(_sig, _frame):
        runner.running = False

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    runner.open()
    frame_interval = 1.0 / max(1, fps)
    last = time.time()
    try:
        while runner.running:
            t0 = time.time()
            dt = min(0.2, max(0.01, t0 - last))
            last = t0

            for ev in runner.poll_keys():
                # ESC/Q on Dashboard exits cleanly back to APPLaunch
                if ev.name == "BACK" and engine.current_id == "dashboard":
                    runner.running = False
                    break
                engine.handle_key(ev)

            if not runner.running:
                break

            img = engine.step(dt)
            runner.blit(img)

            elapsed = time.time() - t0
            sleep_t = frame_interval - elapsed
            if sleep_t > 0.005:
                time.sleep(sleep_t)
    finally:
        runner.close()
