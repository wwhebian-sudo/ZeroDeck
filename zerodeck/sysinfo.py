"""Cross-platform system telemetry & safe passive wireless scanners.

On CardputerZero (Raspberry Pi OS / Linux) this reads real /proc, /sys, nmcli/iw,
bluetoothctl, and i2cdetect data. On desktop preview (Windows/macOS), it gracefully
falls back to realistic demo telemetry so the UI can be tested anywhere.
"""

import os
import platform
import re
import shutil
import socket
import subprocess
import time
from typing import Dict, List, Tuple

IS_LINUX = platform.system() == "Linux"


def _run(cmd: List[str], timeout: float = 2.5) -> str:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=timeout)
        return out.decode("utf-8", errors="ignore")
    except Exception:
        return ""


def get_system_stats() -> Dict:
    stats = {
        "hostname": socket.gethostname() or "cardputer-zero",
        "os": f"{platform.system()} {platform.release()}"[:24],
        "arch": platform.machine() or "aarch64",
        "cpu_pct": 18,
        "ram_used_mb": 148,
        "ram_total_mb": 512,
        "temp_c": 41.5,
        "uptime": "01:24:10",
        "battery_pct": 86,
        "wifi_ok": True,
        "ip": "127.0.0.1",
        "is_demo": not IS_LINUX,
    }

    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        stats["ip"] = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    if IS_LINUX:
        # Uptime
        try:
            with open("/proc/uptime", "r") as f:
                up = int(float(f.read().split()[0]))
            h, rem = divmod(up, 3600)
            m, sec = divmod(rem, 60)
            stats["uptime"] = f"{h:02d}:{m:02d}:{sec:02d}"
        except Exception:
            pass
        # Memory
        try:
            mem = {}
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    parts = line.split()
                    if len(parts) >= 2:
                        mem[parts[0].rstrip(":")] = int(parts[1]) // 1024
            total = mem.get("MemTotal", 512)
            avail = mem.get("MemAvailable", total // 2)
            stats["ram_total_mb"] = total
            stats["ram_used_mb"] = max(0, total - avail)
        except Exception:
            pass
        # CPU temp
        try:
            with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
                stats["temp_c"] = round(int(f.read().strip()) / 1000.0, 1)
        except Exception:
            pass
        # Loadavg -> rough CPU %
        try:
            with open("/proc/loadavg", "r") as f:
                load1 = float(f.read().split()[0])
            cores = os.cpu_count() or 4
            stats["cpu_pct"] = int(min(100, (load1 / cores) * 100))
        except Exception:
            pass
        # Battery (BQ27220 / power_supply)
        for ps in ("/sys/class/power_supply/BAT0/capacity", "/sys/class/power_supply/bq27220-0/capacity"):
            if os.path.exists(ps):
                try:
                    with open(ps, "r") as f:
                        stats["battery_pct"] = int(f.read().strip())
                    break
                except Exception:
                    pass
    else:
        # Subtle live animation for desktop preview
        t = time.time()
        stats["cpu_pct"] = int(16 + 12 * (0.5 + 0.5 * (t % 10) / 10))
        stats["temp_c"] = round(41.2 + (t % 7) * 0.3, 1)
        disk = shutil.disk_usage(os.path.dirname(os.path.abspath(__file__)))
        stats["disk_pct"] = int(disk.used * 100 / max(1, disk.total))
        return stats

    try:
        disk = shutil.disk_usage("/")
        stats["disk_pct"] = int(disk.used * 100 / max(1, disk.total))
    except Exception:
        stats["disk_pct"] = 34
    return stats


def scan_wifi() -> Tuple[List[Dict], bool]:
    """Safe passive WiFi AP scan. Returns (networks, is_live)."""
    if IS_LINUX and shutil.which("nmcli"):
        out = _run(["nmcli", "-t", "-f", "SSID,SIGNAL,CHAN,SECURITY,BSSID", "dev", "wifi", "list"], timeout=4.0)
        nets = []
        for line in out.splitlines():
            parts = re.split(r"(?<!\\):", line)
            if len(parts) >= 4:
                ssid = parts[0].replace(r"\:", ":") or "<Hidden>"
                sig = int(parts[1]) if parts[1].isdigit() else 50
                chan = int(parts[2]) if parts[2].isdigit() else 1
                sec = parts[3] or "Open"
                bssid = parts[4].replace(r"\:", ":") if len(parts) >= 5 else ""
                nets.append({"ssid": ssid, "signal": sig, "rssi": -100 + sig // 2, "chan": chan, "sec": sec, "bssid": bssid})
        if nets:
            nets.sort(key=lambda x: x["signal"], reverse=True)
            return nets[:16], True

    demo = [
        {"ssid": "M5-Lab-5G", "signal": 92, "rssi": -42, "chan": 36, "sec": "WPA2", "bssid": "A4:5E:60:11:22:33"},
        {"ssid": "Studio-Mesh", "signal": 78, "rssi": -56, "chan": 6, "sec": "WPA3", "bssid": "C8:3A:35:84:12:9A"},
        {"ssid": "Home_WiFi", "signal": 68, "rssi": -62, "chan": 1, "sec": "WPA2", "bssid": "50:D2:F5:44:7B:10"},
        {"ssid": "Cafe_Guest", "signal": 54, "rssi": -71, "chan": 11, "sec": "Open", "bssid": "78:44:FD:09:E2:41"},
        {"ssid": "IoT_2.4G", "signal": 42, "rssi": -78, "chan": 6, "sec": "WPA2", "bssid": "E4:65:B8:7C:30:F1"},
        {"ssid": "Printer-Direct", "signal": 31, "rssi": -84, "chan": 1, "sec": "WPA2", "bssid": "00:1A:2B:3C:4D:5E"},
    ]
    return demo, False


def scan_ble() -> Tuple[List[Dict], bool]:
    """Safe passive BLE device scan. Returns (devices, is_live)."""
    if IS_LINUX and shutil.which("bluetoothctl"):
        out = _run(["bluetoothctl", "devices"], timeout=3.0)
        devs = []
        for i, line in enumerate(out.splitlines()):
            m = re.match(r"Device\s+([0-9A-F:]{17})\s+(.*)", line)
            if m:
                mac, name = m.group(1), m.group(2).strip() or "BLE Device"
                devs.append({"mac": mac, "name": name, "rssi": -50 - (i * 7) % 40, "type": "BLE"})
        if devs:
            return devs[:16], True

    demo = [
        {"mac": "E8:9F:6D:21:4A:08", "name": "CardputerZero-BT", "rssi": -46, "type": "LE/Dual"},
        {"mac": "D4:36:39:9C:11:F2", "name": "Mi Band 9", "rssi": -58, "type": "Wearable"},
        {"mac": "A1:7C:02:55:B8:34", "name": "AirPods Pro", "rssi": -63, "type": "Audio"},
        {"mac": "4C:EB:D6:88:19:C0", "name": "TempSensor-01", "rssi": -72, "type": "Sensor"},
        {"mac": "70:B3:D5:12:90:AA", "name": "KeyFob_Beacon", "rssi": -81, "type": "Beacon"},
    ]
    return demo, False


def scan_i2c() -> Tuple[List[str], bool]:
    """Read I2C bus addresses via i2cdetect on Linux."""
    if IS_LINUX and shutil.which("i2cdetect"):
        out = _run(["i2cdetect", "-y", "1"], timeout=2.0)
        addrs = re.findall(r"\b([0-7][0-9a-f])\b", out)
        if addrs:
            return [f"0x{a.upper()}" for a in sorted(set(addrs))], True
    return ["0x55 (BQ27220)", "0x51 (RTC)", "0x68 (IMU)", "0x34 (KeyMatrix)"], False
