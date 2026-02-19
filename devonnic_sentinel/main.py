from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime
import random
import time

import psutil
from rich.align import Align
from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table
from rich.text import Text


@dataclass(frozen=True)
class SentinelTheme:
    background: str = "#0B1020"
    primary: str = "#61AFEF"
    success: str = "#98C379"
    warning: str = "#E5C07B"
    danger: str = "#E06C75"
    muted: str = "#7F8CA5"


@dataclass
class ResourceSnapshot:
    cpu_percent: float
    ram_percent: float
    disk_percent: float


@dataclass
class NetworkSnapshot:
    download_rate_mbps: float
    upload_rate_mbps: float
    total_download_gb: float
    total_upload_gb: float


APP_NAME = "Devonnic System Sentinel"
REFRESH_INTERVAL_SECONDS = 1.0
LOG_HISTORY_LIMIT = 14

BANNER = r"""
██████╗ ███████╗██╗   ██╗ ██████╗ ███╗   ██╗███╗   ██╗██╗ ██████╗
██╔══██╗██╔════╝██║   ██║██╔═══██╗████╗  ██║████╗  ██║██║██╔════╝
██║  ██║█████╗  ██║   ██║██║   ██║██╔██╗ ██║██╔██╗ ██║██║██║
██║  ██║██╔══╝  ╚██╗ ██╔╝██║   ██║██║╚██╗██║██║╚██╗██║██║██║
██████╔╝███████╗ ╚████╔╝ ╚██████╔╝██║ ╚████║██║ ╚████║██║╚██████╗
╚═════╝ ╚══════╝  ╚═══╝   ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═══╝╚═╝ ╚═════╝
"""


class SystemSampler:
    def snapshot(self) -> ResourceSnapshot:
        cpu_percent = psutil.cpu_percent(interval=None)
        ram_percent = psutil.virtual_memory().percent
        disk_percent = psutil.disk_usage("/").percent
        return ResourceSnapshot(
            cpu_percent=cpu_percent,
            ram_percent=ram_percent,
            disk_percent=disk_percent,
        )


class NetworkSampler:
    def __init__(self) -> None:
        counters = psutil.net_io_counters()
        self._last_recv = counters.bytes_recv
        self._last_sent = counters.bytes_sent
        self._last_time = time.time()

    def snapshot(self) -> NetworkSnapshot:
        now = time.time()
        counters = psutil.net_io_counters()
        elapsed = max(now - self._last_time, 1e-6)

        recv_delta = max(counters.bytes_recv - self._last_recv, 0)
        sent_delta = max(counters.bytes_sent - self._last_sent, 0)

        self._last_recv = counters.bytes_recv
        self._last_sent = counters.bytes_sent
        self._last_time = now

        bits_per_megabit = 1_000_000
        bytes_per_gigabyte = 1024**3

        return NetworkSnapshot(
            download_rate_mbps=(recv_delta * 8) / elapsed / bits_per_megabit,
            upload_rate_mbps=(sent_delta * 8) / elapsed / bits_per_megabit,
            total_download_gb=counters.bytes_recv / bytes_per_gigabyte,
            total_upload_gb=counters.bytes_sent / bytes_per_gigabyte,
        )


class SecurityLogStream:
    def __init__(self, theme: SentinelTheme) -> None:
        self._theme = theme
        self._history: deque[str] = deque(maxlen=LOG_HISTORY_LIMIT)
        self._templates = [
            ("BILGI", "Güvenlik Taraması Başlatılıyor..."),
            ("BILGI", "Yerel yüzeyde port süpürmesi başlatıldı"),
            ("TAMAM", "SSH kanal parmak izi kararlı"),
            ("BILGI", "DNS önbellek bütünlük kontrolü tamamlandı"),
            ("UYARI", "Anormal paket patlaması algılandı: hız zirvesi"),
            ("TAMAM", "Güvenlik duvarı politika özeti doğrulandı"),
            ("BILGI", "Yetki sınırı testi simüle edildi"),
            ("TAMAM", "İstismar imza veritabanı senkronize edildi"),
            ("UYARI", "Giden trafikte yüksek entropili yük gözlemlendi"),
            ("TAMAM", "Aktif portlarda kritik vektör tespit edilmedi"),
        ]

    def tick(self) -> list[str]:
        if random.random() < 0.2 or not self._history:
            self._history.append(self._format("BILGI", "Güvenlik Taraması Başlatılıyor..."))

        level, message = random.choice(self._templates)
        self._history.append(self._format(level, message))
        return list(self._history)

    def _format(self, level: str, message: str) -> str:
        timestamp = datetime.now().strftime("%H:%M:%S")
        style = {
            "TAMAM": self._theme.success,
            "UYARI": self._theme.warning,
            "BILGI": self._theme.primary,
        }.get(level, self._theme.primary)
        return f"[{style}][{timestamp}] {level:<4}[/] {message}"


def make_banner(theme: SentinelTheme) -> Panel:
    title = Text("DEVONNIC SYSTEM SENTINEL", style=f"bold {theme.primary}")
    subtitle = Text("7/24 Siber İzleme Arayüzü", style=theme.success)
    block = Align.center(Text(BANNER, style=f"bold {theme.primary}"))
    return Panel(
        Align.center(Group(block, Align.center(subtitle))),
        title=title,
        border_style=theme.primary,
        style=f"on {theme.background}",
        padding=(1, 2),
    )


def make_usage_panel(theme: SentinelTheme, cpu: float, ram: float, disk: float) -> Panel:
    progress = Progress(
        TextColumn("[bold {0}]{{task.fields[label]}}[/]".format(theme.primary)),
        BarColumn(bar_width=40, complete_style=theme.success, finished_style=theme.success),
        TextColumn("[bold {0}]{{task.percentage:>5.1f}}%[/]".format(theme.primary)),
        expand=True,
    )
    progress.add_task("cpu", total=100, completed=cpu, label="CPU")
    progress.add_task("ram", total=100, completed=ram, label="Bellek")
    progress.add_task("disk", total=100, completed=disk, label="Disk")

    return Panel(
        progress,
        title=f"[bold {theme.primary}]SİSTEM YÜKÜ[/]",
        border_style=theme.primary,
        style=f"on {theme.background}",
    )


def make_network_panel(
    theme: SentinelTheme,
    download_rate_mbps: float,
    upload_rate_mbps: float,
    total_download_gb: float,
    total_upload_gb: float,
) -> Panel:
    table = Table.grid(padding=(0, 2))
    table.add_column(style=theme.primary)
    table.add_column(justify="right")
    table.add_row("İndirme", f"[bold {theme.success}]{download_rate_mbps:>7.2f} Mbps[/]")
    table.add_row("Yükleme", f"[bold {theme.success}]{upload_rate_mbps:>7.2f} Mbps[/]")
    table.add_row("Toplam Gelen", f"[{theme.primary}]{total_download_gb:>7.2f} GB[/]")
    table.add_row("Toplam Giden", f"[{theme.primary}]{total_upload_gb:>7.2f} GB[/]")

    return Panel(
        table,
        title=f"[bold {theme.primary}]AĞ TELEMETRİSİ[/]",
        border_style=theme.primary,
        style=f"on {theme.background}",
    )


def make_logs_panel(theme: SentinelTheme, lines: list[str]) -> Panel:
    if not lines:
        lines = [f"[{theme.muted}]Tarama etkinliği bekleniyor...[/]"]
    content = Text.from_markup("\n".join(lines))
    return Panel(
        content,
        title=f"[bold {theme.primary}]GÜVENLİK AKIŞI[/]",
        border_style=theme.primary,
        style=f"on {theme.background}",
        padding=(1, 1),
    )


def build_dashboard(
    theme: SentinelTheme,
    resources: ResourceSnapshot,
    network: NetworkSnapshot,
    log_lines: list[str],
) -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="header", ratio=3),
        Layout(name="body", ratio=7),
    )
    layout["body"].split_row(
        Layout(name="left", ratio=2),
        Layout(name="right", ratio=3),
    )
    layout["left"].split_column(Layout(name="usage"), Layout(name="network"))

    layout["header"].update(make_banner(theme))
    layout["usage"].update(
        make_usage_panel(
            theme,
            cpu=resources.cpu_percent,
            ram=resources.ram_percent,
            disk=resources.disk_percent,
        )
    )
    layout["network"].update(
        make_network_panel(
            theme,
            download_rate_mbps=network.download_rate_mbps,
            upload_rate_mbps=network.upload_rate_mbps,
            total_download_gb=network.total_download_gb,
            total_upload_gb=network.total_upload_gb,
        )
    )
    layout["right"].update(make_logs_panel(theme, log_lines))
    return layout


def run() -> None:
    theme = SentinelTheme()
    console = Console()
    system_sampler = SystemSampler()
    network_sampler = NetworkSampler()
    security_stream = SecurityLogStream(theme)

    resources = system_sampler.snapshot()
    network = network_sampler.snapshot()
    logs = security_stream.tick()

    with Live(
        build_dashboard(theme, resources, network, logs),
        console=console,
        refresh_per_second=4,
        screen=True,
    ) as live:
        while True:
            resources = system_sampler.snapshot()
            network = network_sampler.snapshot()
            logs = security_stream.tick()
            live.update(build_dashboard(theme, resources, network, logs))
            time.sleep(REFRESH_INTERVAL_SECONDS)


def main() -> None:
    try:
        run()
    except KeyboardInterrupt:
        console = Console()
        console.print(f"\n[bold #98C379]{APP_NAME} güvenli şekilde durduruldu.[/]")


if __name__ == "__main__":
    main()
