"""Registry of all ZeroDeck apps."""

from .ble_radar import BleRadarApp
from .chrono import ChronoApp
from .dashboard import DashboardApp
from .file_vault import FileVaultApp
from .hw_diag import HWDiagApp
from .launcher import LauncherApp
from .macro_lab import MacroLabApp
from .net_radar import NetRadarApp
from .settings import SettingsApp
from .signal_lab import SignalLabApp
from .toolbox import ToolboxApp

ALL_APP_CLASSES = [
    DashboardApp,
    LauncherApp,
    ChronoApp,
    NetRadarApp,
    BleRadarApp,
    SignalLabApp,
    FileVaultApp,
    HWDiagApp,
    MacroLabApp,
    ToolboxApp,
    SettingsApp,
]
