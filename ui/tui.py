"""
TUI-Modul — Rich-basierte Terminal-UI
"""
import shutil
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import box

console = Console()


def show_status():
    """Zeigt System-Status an."""
    import psutil
    
    # Plattenbelegung
    disk = shutil.disk_usage("/")
    disk_percent = (disk.used / disk.total) * 100
    
    disk_color = "green" if disk_percent < 70 else "yellow" if disk_percent < 85 else "red"
    
    # RAM
    mem = psutil.virtual_memory()
    
    # CPU
    cpu_percent = psutil.cpu_percent(interval=1)
    
    table = Table(box=box.ROUNDED, show_header=False, border_style="magenta")
    table.add_column("Metrik", style="cyan")
    table.add_column("Wert", style="white")
    
    table.add_row("💾 Festplatte /", f"[{disk_color}]{disk.percent}% verwendet ({shutil._humanize(disk.used)} / {shutil._humanize(disk.total)})[/{disk_color}]")
    table.add_row("🧠 RAM", f"{mem.percent}% verwendet ({shutil._humanize(mem.used)} / {shutil._humanize(mem.total)})")
    table.add_row("⚡ CPU", f"{cpu_percent}% Auslastung")
    table.add_row("🔄 Uptime", f"{psutil.boot_time()}")
    
    console.print(Panel(table, title="[bold]System-Status[/bold]", border_style="magenta"))


def show_progress(scanner_name: str, items_found: int, total_size: int):
    """Zeigt Fortschritt an."""
    console.print(f"  [green]✓[/green] {scanner_name}: {items_found} Elemente gefunden")


def confirm_cleanup(total_items: int, total_size: str) -> bool:
    """Fragt nach Bestätigung."""
    console.print(f"\n[bold red]⚠️  BIST DU SICHER?[/bold red]")
    console.print(f"   Das wird [bold]{total_items} Elemente[/bold] löschen ({total_size})")
    
    response = console.input("\n[bold]Tipp 'JA' zum Fortfahren: [/bold]")
    return response.strip().upper() == "JA"
