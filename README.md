<!-- en-overview-added -->
> **English Overview** · *Full Chinese documentation is preserved below.*

# ZeroDeck

Original 320×170 tactical pocket multi-tool for **M5Stack CardputerZero** running natively on `/dev/fb0` + `tca8418c` evdev.

- **Hardware / Platform**: M5Stack CardputerZero (ARM64 Linux, 320×170)
- **Author**: [Hebian (`wwhebian-sudo`)](https://github.com/wwhebian-sudo)

---

# ZeroDeck — CardputerZero 原创 320×170 口袋多功能工具箱

> 面向 **M5Stack CardputerZero**（Raspberry Pi CM0 / Linux / 320×170 LCD / 46键）的全新原创设计。

## 为什么不能直接刷入 `Flipper-cardputer_adv-CN-v2.0B3-b3.bin`？

| 对比项 | Cardputer ADV (原固件) | CardputerZero (目标设备) |
| :--- | :--- | :--- |
| 主控芯片 | ESP32-S3FN8 (双核 LX7 MCU) | 树莓派 CM0 (RP3A0 四核 Cortex-A53) |
| 系统环境 | FreeRTOS / 裸机固件 `.bin` | Linux (Raspberry Pi OS / Debian) |
| 屏幕分辨率 | 1.14″ **240 × 135** | 1.9″ **320 × 170** (更宽，多 33% 空间) |
| 键盘 | 56 键 I2C 矩阵 | 46 键矩阵键盘 (`evdev`) |

因此 **`.bin` 固件无法直接刷入**，但可以用原生 Linux 软件重新打造体验更流畅、画面更清晰的原创工具箱。

## 原创与优化亮点（非换皮 / 非抄袭）

1. **全新视觉识别系统**：摒弃 Flipper 标志性的橙黑配色、像素字体和海豚动画，改为专为 `320×170` 宽屏设计的 **Tactical Glass Card HUD**（战术毛玻璃卡片风）。
2. **4 套原创主题实时切换**：`青锋 (Teal)`、`星夜 (Indigo)`、`琥珀 (Amber)`、`霜绿 (Mint)`。
3. **动态脉冲核心桌面 (Zero Core)**：实时显示雷达扫描动画、大号时钟、CPU/RAM/温度/IP/运行时间遥测与底部 5 键快捷坞。
4. **安全合法范围**：保留并优化了日常、分析与诊断类工具；**刻意不包含** 无线干扰器 (`jammer`)、BLE 广播垃圾 (`ble_spam`)、WiFi 断流攻击、密钥破解或恶意 HID 注入模块。

## 内置 10 大功能模块

- **桌面总览 (Dashboard)** — 动态雷达核心、实时时间、系统遥测与底部快捷坞
- **应用中心 (Launcher)** — `2×5` 宽屏卡片网格，支持 `1-9/0` 数字直达
- **数码管时钟 (Chrono)** — 7 段数码管时钟、秒表、25 分钟番茄专注钟
- **WiFi 雷达 (NetRadar)** — 只读被动 AP 扫描、信号条、信道与加密方式（Linux 调用 `nmcli`）
- **蓝牙探测 (BLERadar)** — 只读 BLE 设备雷达分布图与 MAC/RSSI 列表（Linux 调用 `bluetoothctl`）
- **信号实验室 (SignalLab)** — 安全只读 `.sub` / `.ir` / `.nfc` 元数据解析与脉冲波形预览
- **档案管理 (FileVault)** — 键盘文件浏览器、星标收藏、文本预览
- **硬件诊断 (HWDiag)** — CPU/RAM/磁盘/电量仪表盘、CardputerZero EXT 14P/Grove 引脚速查、I2C 扫描、46 键输入测试
- **宏与脚本 (MacroLab)** — DuckyScript 语法静态校验（Dry-run 不执行注入）与本地 Python 脚本运行器
- **口袋工具 (Toolbox)** — 进制转换器 (DEC/HEX/OCT/BIN)、骰子/硬币随机器、贪吃蛇小游戏
- **系统设置 (Settings)** — 主题切换、中英文切换、12/24h、秒针/音效开关、关于页

## 快捷键说明

- 方向键 / `WASD` / `HJKL`：移动选择
- `Enter` / `Space`：确定 / 打开
- `Esc` / `Backspace` / `Q`：返回
- `Tab`：快速进入应用中心 / 切换子工具
- `1-9` / `0`：应用中心一键启动
- `F11`：切换全屏（桌面预览）
- `F12`：退出（桌面预览）

## 运行与部署

### 1. 电脑桌面预览（Windows / macOS / Linux）
```bash
python main.py --scale 3
```
切换主题启动：`python main.py --theme amber`

### 2. 部署到 CardputerZero
将整个 `ZeroDeck` 目录复制到 CardputerZero 上，然后执行：
```bash
cd ~/ZeroDeck
bash deploy/install_on_zero.sh
python3 ~/ZeroDeck/main.py --fullscreen
```
