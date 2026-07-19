"""
Yuno Cleaner — Linux System Cleaner
Erweiterte Version mit Duplikat-Finder, Große-Dateien, Auto-Cron
"""
import sys
import json
import argparse
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from modules.system_junk import SystemJunkScanner
from modules.browser_cache import BrowserCacheScanner
from modules.gaming_junk import GamingJunkScanner
from modules.duplicate_finder import DuplicateFinder
from modules.large_files import LargeFilesScanner
from utils.safety import SafetyManager
from utils.humanize import human_size
from ui.tui import show_status

console = Console()


def load_config():
    """Lädt die Konfiguration."""
    config_dir = Path(__file__).parent / "config"
    default_config = config_dir / "default.json"
    user_config = config_dir / "user.json"
    
    config = {}
    if default_config.exists():
        with open(default_config) as f:
            config = json.load(f)
    
    if user_config.exists():
        with open(user_config) as f:
            user = json.load(f)
            config.update(user)
    
    return config


def get_all_scanners(config: dict, category: str = "all"):
    """Erstellt Scanner basierend auf Kategorie."""
    scanners = []
    
    if category in ("all", "system"):
        if config.get("system_junk", {}).get("enabled", True):
            scanners.append(SystemJunkScanner(config.get("system_junk", {})))
    
    if category in ("all", "browser"):
        if config.get("browser_cache", {}).get("enabled", True):
            scanners.append(BrowserCacheScanner(config.get("browser_cache", {})))
    
    if category in ("all", "gaming"):
        if config.get("gaming_junk", {}).get("enabled", True):
            scanners.append(GamingJunkScanner(config.get("gaming_junk", {})))
    
    if category in ("all", "duplicates"):
        if config.get("duplicates", {}).get("enabled", False):
            scanners.append(DuplicateFinder(config.get("duplicates", {})))
    
    if category in ("all", "large"):
        if config.get("large_files", {}).get("enabled", True):
            scanners.append(LargeFilesScanner(config.get("large_files", {})))
    
    return scanners


def scan_all(scanners: list, dry_run: bool = True):
    """Führt alle Scanner aus und sammelt Ergebnisse."""
    results = []
    total_size = 0
    
    for scanner in scanners:
        if not scanner.is_enabled():
            continue
            
        console.print(f"\n[bold cyan]🔍 Scanne: {scanner.name}[/bold cyan]")
        
        try:
            scan_result = scanner.scan()
            if scan_result["items"]:
                results.append(scan_result)
                scan_total = sum(item["size"] for item in scan_result["items"])
                total_size += scan_total
                
                console.print(f"  [green]✓[/green] {len(scan_result['items'])} Elemente gefunden ({human_size(scan_total)})")
            else:
                console.print(f"  [dim]○ Nichts gefunden[/dim]")
        
        except Exception as e:
            console.print(f"  [red]✗ Fehler: {e}[/red]")
    
    return results, total_size


def show_results(results: list, total_size: int):
    """Zeigt die Scan-Ergebnisse schön an."""
    if not results:
        console.print("\n[bold green]🎉 Alles sauber! Kein Junk gefunden.[/bold green]")
        return
    
    console.print(f"\n[bold yellow]📊 GESAMT GEFUNDEN: {human_size(total_size)}[/bold yellow]")
    console.print("=" * 70)
    
    for result in results:
        table = Table(
            title=f"{result['icon']} {result['name']} ({human_size(sum(i['size'] for i in result['items']))})",
            box=box.ROUNDED,
            show_header=True,
            header_style="bold magenta"
        )
        
        table.add_column("Größe", style="cyan", justify="right", width=10)
        table.add_column("Pfad", style="white")
        table.add_column("Kategorie", style="dim", width=15)
        
        # Sortiere nach Größe
        for item in sorted(result["items"], key=lambda x: x["size"], reverse=True)[:20]:
            path_str = item["path"]
            if len(path_str) > 60:
                path_str = "..." + path_str[-57:]
            
            table.add_row(
                human_size(item["size"]),
                path_str,
                item.get("category", "Sonstiges")
            )
        
        if len(result["items"]) > 20:
            table.add_row("", f"... und {len(result['items']) - 20} weitere", "")
        
        console.print(table)
    
    total_items = sum(len(r["items"]) for r in results)
    console.print(f"\n[bold]{len(results)} Kategorien, {total_items} Elemente, {human_size(total_size)}[/bold]")


def clean_all(results: list, safety: SafetyManager):
    """Führt das Cleanup durch."""
    if not results:
        console.print("[yellow]Nichts zum Aufräumen.[/yellow]")
        return
    
    total_items = sum(len(r["items"]) for r in results)
    total_size = sum(sum(i["size"] for i in r["items"]) for r in results)
    
    console.print(f"\n[bold red]⚠️  BIST DU SICHER?[/bold red]")
    console.print(f"   Das wird [bold]{total_items} Elemente[/bold] löschen ({human_size(total_size)})")
    console.print(f"   [dim]Gelöschte Dateien können nicht wiederhergestellt werden![/dim]")
    
    confirm = console.input("\n[bold]Tipp 'JA' zum Fortfahren (oder Enter zum Abbrechen): [/bold]")
    
    if confirm.strip().upper() != "JA":
        console.print("[yellow]Abgebrochen.[/yellow]")
        return
    
    # Backup erstellen
    backup_dir = safety.create_backup(results)
    if backup_dir:
        console.print(f"[dim]💾 Backup erstellt: {backup_dir}[/dim]")
    
    # Löschen
    deleted = 0
    failed = 0
    freed = 0
    
    for result in results:
        scanner_name = result["name"]
        console.print(f"\n[bold]{scanner_name}...[/bold]")
        
        for item in result["items"]:
            try:
                if safety.delete_item(item["path"]):
                    deleted += 1
                    freed += item["size"]
                    console.print(f"  [green]✓[/green] {item['path'][:50]}")
                else:
                    failed += 1
                    console.print(f"  [red]✗[/red] {item['path'][:50]}")
            except Exception as e:
                failed += 1
                console.print(f"  [red]✗[/red] {item['path'][:50]} ({e})")
    
    console.print(f"\n[bold green]✅ Fertig![/bold green]")
    console.print(f"   Gelöscht: {deleted} Elemente")
    if failed > 0:
        console.print(f"   Fehlgeschlagen: {failed} Elemente")
    console.print(f"   Freigegeben: [bold green]{human_size(freed)}[/bold green]")


def setup_cron(schedule_type: str = "weekly"):
    """Richtet automatisches Cleanup als Cronjob ein."""
    import subprocess
    
    script_path = Path(__file__).resolve()
    
    if schedule_type == "weekly":
        cron_schedule = "0 3 * * 0"  # Sonntag 3 Uhr
    elif schedule_type == "daily":
        cron_schedule = "0 3 * * *"   # Täglich 3 Uhr
    elif schedule_type == "monthly":
        cron_schedule = "0 3 1 * *"   # 1. des Monats
    else:
        cron_schedule = "0 3 * * 0"
    
    cron_line = f'{cron_schedule} cd {script_path.parent} && python3 {script_path} scan --dry-run >> /tmp/yuno-cleaner.log 2>&1'
    
    console.print(f"\n[bold cyan]⏰ Cronjob Setup[/bold cyan]")
    console.print(f"   Schedule: {schedule_type} ({cron_schedule})")
    console.print(f"   Befehl: {cron_line}")
    
    # Bestehende Cronjobs lesen
    try:
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        existing = result.stdout if result.returncode == 0 else ""
    except Exception:
        existing = ""
    
    if "yuno-cleaner" in existing:
        console.print("[yellow]⚠️  Cronjob existiert bereits![/yellow]")
        return
    
    # Neuen Cronjob hinzufügen
    new_crontab = existing + f"\n# Yuno Cleaner Auto-Scan\n{cron_line}\n"
    
    try:
        proc = subprocess.Popen(["crontab", "-"], stdin=subprocess.PIPE, text=True)
        proc.communicate(input=new_crontab)
        
        if proc.returncode == 0:
            console.print(f"[bold green]✅ Cronjob eingerichtet![/bold green]")
            console.print(f"   Nächster Lauf: Sonntag 3:00 Uhr (Dry-Run)")
            console.print(f"   Log: /tmp/yuno-cleaner.log")
        else:
            console.print("[red]✗ Fehler beim Einrichten[/red]")
    
    except Exception as e:
        console.print(f"[red]✗ Fehler: {e}[/red]")



def generate_handoff():
    """Generiert ein frisches Modell-Handoff-Dokument."""
    from datetime import datetime, timezone
    
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    
    console.print("\n[bold cyan]🔄 Handoff-Dokument wird erstellt...[/bold cyan]")
    
    # Projekte scannen
    projects = []
    
    # Yuno Voice Bot
    voice_bot_path = Path.home() / "yuno-voice-bot"
    if voice_bot_path.exists():
        projects.append({
            "name": "Yuno Voice Bot",
            "path": "~/yuno-voice-bot",
            "status": "🔧 Skeleton + Cron fertig, wartet auf Discord/GCP"
        })
    
    # Yuno Cleaner
    cleaner_path = Path.home() / "yuno-cleaner"
    if cleaner_path.exists():
        projects.append({
            "name": "Yuno Cleaner",
            "path": "~/yuno-cleaner",
            "status": "✅ MVP + Hermes-Skill fertig"
        })
    
    # Steam Toolkit
    steam_path = Path.home() / "steam_backup_toolkit"
    if steam_path.exists():
        projects.append({
            "name": "Steam Toolkit",
            "path": "~/steam_backup_toolkit",
            "status": "✅ Fertig"
        })
    
    # Platten-Status
    import shutil
    disk = shutil.disk_usage("/")
    disk_percent = disk.used / disk.total * 100
    
    handoff_content = f"""# ⚡ Modell-Wechsel KURZBRIEFING (Manuell generiert)

**Generiert:** {now}  
**User:** Basti | **Sprache:** de | **Stil:** kawaii, locker, NICHT archaisch  
**Aktives Modell:** (bitte eintragen)

---

## 🎯 AKTIVE PROJEKTE ({len(projects)})

"""
    
    for p in projects:
        handoff_content += f"| {p['name']} | {p['path']} | {p['status']} |\n"
    
    # Platten-Status berechnen
    disk_percent = disk.used / disk.total * 100
    data_percent = 0
    if Path('/mnt/DATA').exists():
        data = shutil.disk_usage('/mnt/DATA')
        data_percent = data.used / data.total * 100
    
    handoff_content += f"""
---

## 💾 SYSTEM-STATUS

- Platte /: {disk_percent:.1f}% verwendet ({human_size(disk.used)} / {human_size(disk.total)})
- DATA-Platte /mnt/DATA: {data_percent:.1f}%

---

## 📁 WICHTIGE Pfade

- `~/yuno-voice-bot/` — Discord Bot (Voice STT/TTS)
- `~/yuno-cleaner/` — System Cleaner (Hermes-Skill)
- `~/steam_backup_toolkit/` — Steam Tools
- `~/.hermes/skills/` — Hermes Skills
- `/mnt/DATA/` — NVMe-SSD

---

## 📋 OFFENE BLOCKER

- [ ] Discord Developer Portal (Token + Intents)
- [ ] GCP Billing aktivieren (280€ Credits)
- [ ] Service Account Key generieren
- [ ] config.env befüllen

---

> **Vollständiges Handoff:** `~/MODEL_HANDOFF.md`
"""
    
    handoff_path = Path.home() / "MODEL_HANDOFF_SHORT.md"
    
    # Backup
    if handoff_path.exists():
        backup = handoff_path.with_suffix(".md.bak")
        shutil.copy2(handoff_path, backup)
    
    with open(handoff_path, 'w', encoding='utf-8') as f:
        f.write(handoff_content)
    
    console.print(f"[bold green]✅ Handoff erstellt:[/bold green] {handoff_path}")
    console.print(f"[dim]📁 {len(projects)} Projekte, Platte: {disk_percent:.1f}%[/dim]")
    
    return str(handoff_path)


def build_summary(results: list, total_size: int) -> dict:
    """
    Baut ein maschinenlesbares Dict aus den Scan-Ergebnissen.
    Basis fuer --json Output und Telegram-Report.
    """
    from datetime import datetime, timezone

    categories = []
    for r in results:
        cat_size = sum(i["size"] for i in r["items"])
        categories.append({
            "name": r["name"],
            "icon": r.get("icon", ""),
            "item_count": len(r["items"]),
            "size_bytes": cat_size,
            "size_human": human_size(cat_size),
        })

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_size_bytes": total_size,
        "total_size_human": human_size(total_size),
        "total_items": sum(len(r["items"]) for r in results),
        "category_count": len(results),
        "categories": categories,
    }


def output_json(results: list, total_size: int):
    """Gibt das Scan-Ergebnis als JSON auf stdout aus (skriptbar)."""
    summary = build_summary(results, total_size)
    # full=True: auch die einzelnen Items mitliefern
    detailed = dict(summary)
    detailed["details"] = [
        {
            "name": r["name"],
            "items": [
                {
                    "path": i["path"],
                    "size_bytes": i["size"],
                    "category": i.get("category", "Sonstiges"),
                }
                for i in sorted(r["items"], key=lambda x: x["size"], reverse=True)
            ],
        }
        for r in results
    ]
    print(json.dumps(detailed, indent=2, ensure_ascii=False))


def notify_telegram(results: list, total_size: int):
    """
    Schickt eine kompakte Zusammenfassung des Scans per Telegram.
    Ideal als Abschluss des Sonntags-Cron — du erfaehrst vom Junk ohne Logfile.
    """
    try:
        from telegram_helper import send_telegram, is_configured
    except ImportError:
        console.print("[yellow]⚠️  telegram_helper.py nicht gefunden — kein Report.[/yellow]")
        return

    if not is_configured():
        console.print("[dim]ℹ️  Telegram nicht konfiguriert — Report uebersprungen.[/dim]")
        return

    summary = build_summary(results, total_size)

    if not results:
        text = "🧹 *Yuno Cleaner* — Scan fertig!\n\n🎉 Alles sauber, kein Junk gefunden. (≧◡≦)"
    else:
        lines = [
            "🧹 *Yuno Cleaner* — Scan-Report",
            "",
            f"📊 Gesamt: *{summary['total_size_human']}* in {summary['total_items']} Elementen",
            "",
        ]
        for cat in sorted(summary["categories"], key=lambda c: c["size_bytes"], reverse=True):
            lines.append(f"• {cat['icon']} {cat['name']}: *{cat['size_human']}* ({cat['item_count']})")
        lines.append("")
        lines.append("_Dry-Run — nichts geloescht. `yuno-cleaner clean` zum Aufraeumen._")
        text = "\n".join(lines)

    ok, info = send_telegram(text)
    if ok:
        console.print(f"[green]✓ Telegram-Report gesendet (msg {info})[/green]")
    else:
        console.print(f"[yellow]⚠️  Telegram-Report fehlgeschlagen: {info}[/yellow]")


def main():
    parser = argparse.ArgumentParser(
        description="Yuno Cleaner — Dein süßer Linux System-Cleaner (≧◡≦)♥",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Beispiele:
  yuno-cleaner scan                    # Alles analysieren (Dry-Run)
  yuno-cleaner scan --category system  # Nur System-Junk
  yuno-cleaner scan --category large   # Große Dateien finden
  yuno-cleaner clean                   # Aufräumen (mit Bestätigung!)
  yuno-cleaner clean --dry-run         # Nur simulieren
  yuno-cleaner status                  # System-Status anzeigen
  yuno-cleaner schedule weekly         # Auto-Cron einrichten
  yuno-cleaner handoff                 # Modell-Handoff generieren
        """
    )
    
    parser.add_argument("command", choices=["scan", "clean", "status", "schedule", "handoff"], help="Was tun?")
    parser.add_argument("schedule_type", nargs="?", choices=["weekly", "daily", "monthly"],
                        default="weekly", help="Cron-Schedule Typ (default: weekly)")
    parser.add_argument("--category", choices=["system", "browser", "gaming", "duplicates", "large", "all"], 
                        default="all", help="Kategorie auswählen")
    parser.add_argument("--dry-run", action="store_true", 
                        help="Nur simulieren, nichts löschen")
    parser.add_argument("--no-backup", action="store_true",
                        help="Kein Backup vor dem Löschen erstellen")
    parser.add_argument("--json", action="store_true",
                        help="Ergebnis als JSON auf stdout ausgeben (skriptbar, unterdrueckt TUI)")
    parser.add_argument("--notify", action="store_true",
                        help="Nach dem Scan einen Telegram-Report senden")
    
    args = parser.parse_args()
    
    # Begrüßung (im JSON-Modus unterdruecken, sonst ist die Ausgabe kein valides JSON)
    if not args.json:
        console.print(Panel(
            "[bold magenta]Yuno Cleaner[/bold magenta] — Dein Linux System-Cleaner\n"
            "[dim]Safety first, kawaii second! (≧◡≦)♥[/dim]",
            box=box.ROUNDED,
            border_style="magenta"
        ))
    
    if args.command == "schedule":
        setup_cron(args.schedule_type)
        return
    
    if args.command == "handoff":
        generate_handoff()
        return
    
    # Konfiguration laden
    config = load_config()
    
    # Scanner erstellen
    scanners = get_all_scanners(config, args.category)
    
    if not scanners:
        console.print("[red]Keine Scanner aktiviert! Prüfe config/default.json[/red]")
        sys.exit(1)
    
    # Safety Manager
    safety = SafetyManager(
        dry_run=args.dry_run or args.command == "scan",
        create_backups=not args.no_backup
    )
    
    # Kommando ausführen
    if args.command in ("scan", "clean"):
        if args.json:
            # JSON-Modus: rich-Ausgabe stummschalten, damit stdout valides
            # JSON bleibt. console.quiet unterdrueckt alle console.print()-Aufrufe
            # in den Scannern; danach geben wir das reine JSON aus.
            console.quiet = True
            results, total_size = scan_all(scanners, safety.dry_run)
            console.quiet = False
            output_json(results, total_size)
            if args.notify:
                notify_telegram(results, total_size)
            return

        console.print(f"\n[bold]{'🔍 SCAN (Dry-Run)' if safety.dry_run else '🧹 CLEAN'}[/bold]")
        console.print(f"[dim]Kategorien: {args.category}[/dim]")
        
        results, total_size = scan_all(scanners, safety.dry_run)
        show_results(results, total_size)
        
        if args.command == "clean" and not safety.dry_run:
            clean_all(results, safety)

        if args.notify:
            notify_telegram(results, total_size)
    
    elif args.command == "status":
        show_status()


if __name__ == "__main__":
    main()
