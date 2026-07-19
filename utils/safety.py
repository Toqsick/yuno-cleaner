"""
Safety Manager — Verantwortlich für Dry-Run, Backups und sicheres Löschen
"""
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path


class SafetyManager:
    """Verwaltet Sicherheitsaspekte des Cleaners."""
    
    def __init__(self, dry_run: bool = True, create_backups: bool = True):
        self.dry_run = dry_run
        self.create_backups = create_backups
        self.backup_dir = None
        self.deleted_count = 0
        self.failed_count = 0
    
    def create_backup(self, results: list) -> str:
        """Erstellt ein Backup der zu löschenden Dateien."""
        if not self.create_backups or self.dry_run:
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.backup_dir = Path.home() / ".yuno-cleaner" / "backups" / timestamp
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        
        for result in results:
            for item in result["items"]:
                source = Path(item["path"])
                if source.exists():
                    # Relativen Pfad im Backup erstellen
                    relative = source.relative_to(Path.home()) if str(source).startswith(str(Path.home())) else source.name
                    target = self.backup_dir / relative
                    target.parent.mkdir(parents=True, exist_ok=True)
                    
                    if source.is_file():
                        shutil.copy2(source, target)
                    elif source.is_dir():
                        shutil.copytree(source, target, dirs_exist_ok=True)
        
        return str(self.backup_dir)
    
    def delete_item(self, path: str) -> bool:
        """Löscht ein Element sicher."""
        if self.dry_run:
            return True
        
        try:
            item = Path(path)
            if not item.exists():
                return True  # Schon weg
            
            if item.is_file():
                item.unlink()
            elif item.is_dir():
                shutil.rmtree(item)
            
            self.deleted_count += 1
            return True
        
        except Exception:
            self.failed_count += 1
            return False
    
    def simulate_delete(self, path: str) -> bool:
        """Simuliert das Löschen (für Dry-Run)."""
        return True
    
    def get_stats(self) -> dict:
        """Gibt Statistiken zurück."""
        return {
            "deleted": self.deleted_count,
            "failed": self.failed_count,
            "dry_run": self.dry_run,
            "backup_dir": str(self.backup_dir) if self.backup_dir else None
        }
