#!/usr/bin/env python3
import platform, datetime

print("=== ZeroDeck SysReport ===")
print("Host:", platform.node())
print("OS  :", platform.system(), platform.release())
print("Arch:", platform.machine())
print("Time:", datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
