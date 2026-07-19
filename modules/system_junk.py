"""
System-Junk Scanner
Findet APT-Cache, Logs, Thumbnails, Trash, etc.
"""
import os
import glob
import subprocess
from pathlib import Path
from .base_scanner import BaseScanner


class SystemJunkScanner(BaseScanner):
    """Scannt das System nach Junk-Dateien."""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.name = "System-Junk"
        self.icon = "🗑️"
        self.description = "APT-Cache, Logs, Thumbnails, Papierkorb"
    
    def scan(self) -> dict:
        items = []
        
        # 1. APT-Cache (nur wenn root oder wenn vorhanden)
        items.extend(self._scan_apt_cache())
        
        # 2. Thumbnail-Cache
        items.extend(self._scan_thumbnails())
        
        # 3. Temp-Dateien
        items.extend(self._scan_temp_files())
        
        # 4. System-Logs (journalctl)
        items.extend(self._scan_system_logs())
        
        # 5. Crash-Dumps
        items.extend(self._scan_crash_dumps())
        
        return {
            "name": self.name,
            "icon": self.icon,
            "items": items
        }
    
    def _scan_apt_cache(self) -> list:
        """Scannt den APT-Cache."""
        items = []
        apt_cache = Path("/var/cache/apt/archives/")
        
        if apt_cache.exists() and os.access(apt_cache, os.R_OK):
            # Nur .deb-Dateien, nicht den gesamten Ordner
            for deb in apt_cache.glob("*.deb"):
                items.append({
                    "path": str(deb),
                    "size": deb.stat().st_size,
                    "category": "APT-Cache",
                    "description": "Heruntergeladene Pakete"
                })
        
        # User-level apt cache (für apt ohne sudo)
        user_apt = Path.home() / ".cache/apt/archives"
        if user_apt.exists():
            for deb in user_apt.glob("*.deb"):
                items.append({
                    "path": str(deb),
                    "size": deb.stat().st_size,
                    "category": "APT-Cache",
                    "description": "Heruntergeladene Pakete"
                })
        
        return items
    
    def _scan_thumbnails(self) -> list:
        """Scannt den Thumbnail-Cache."""
        items = []
        thumbs = Path.home() / ".cache/thumbnails"
        
        if thumbs.exists():
            total_size = 0
            count = 0
            for f in thumbs.rglob("*"):
                if f.is_file():
                    total_size += f.stat().st_size
                    count += 1
            
            if total_size > 0:
                items.append({
                    "path": str(thumbs),
                    "size": total_size,
                    "category": "Thumbnails",
                    "description": f"{count} Thumbnail-Dateien"
                })
        
        return items
    
    def _scan_temp_files(self) -> list:
        """Scannt temporäre Dateien."""
        items = []
        
        # ~/.cache/ (ohne thumbnails, die sind schon gescannt)
        cache = Path.home() / ".cache"
        if cache.exists():
            # Python cache
            for pycache in cache.rglob("__pycache__"):
                size = self._get_dir_size(pycache)
                if size > 1024**2:  # > 1MB
                    items.append({
                        "path": str(pycache),
                        "size": size,
                        "category": "Python-Cache",
                        "description": "Kompilierte Python-Dateien"
                    })
            
            # pip cache
            pip_cache = cache / "pip"
            if pip_cache.exists():
                size = self._get_dir_size(pip_cache)
                if size > 1024**2:
                    items.append({
                        "path": str(pip_cache),
                        "size": size,
                        "category": "pip-Cache",
                        "description": "Pip-Paket-Cache"
                    })
        
        return items
    
    def _scan_system_logs(self) -> list:
        """Scannt System-Logs."""
        items = []
        
        # journalctl-Größe checken
        try:
            result = subprocess.run(
                ["journalctl", "--disk-usage"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                # Output: "Archived and active journals take up 4.0G in the file system."
                import re
                match = re.search(r'(\d+\.?\d*)([KMGTP]?)', result.stdout)
                if match:
                    size_str = match.group(0)
                    # Konvertiere zu Bytes
                    multipliers = {'K': 1024, 'M': 1024**2, 'G': 1024**3, 'T': 1024**4}
                    number = float(re.match(r'(\d+\.?\d*)', size_str).group(1))
                    unit = re.search(r'[KMGTP]', size_str)
                    multiplier = multipliers.get(unit.group(0) if unit else 'M', 1024**2)
                    size = int(number * multiplier)
                    
                    if size > 100 * 1024**2:  # > 100MB
                        items.append({
                            "path": "/var/log/journal/",
                            "size": size,
                            "category": "System-Logs",
                            "description": "journalctl Logs"
                        })
        except (subprocess.TimeoutExpired, Exception):
            pass
        
        return items
    
    def _scan_crash_dumps(self) -> list:
        """Scannt Crash-Dumps."""
        items = []
        
        # systemd-coredump
        coredump = Path("/var/lib/systemd/coredump")
        if coredump.exists() and os.access(coredump, os.R_OK):
            size = self._get_dir_size(coredump)
            if size > 1024**2:
                items.append({
                    "path": str(coredump),
                    "size": size,
                    "category": "Crash-Dumps",
                    "description": "Core-Dumps von Abstürzen"
                })
        
        return items
    
    def _get_dir_size(self, path: Path) -> int:
        """Berechnet die Größe eines Ordners."""
        total = 0
        try:
            for entry in path.rglob("*"):
                if entry.is_file():
                    total += entry.stat().st_size
        except (PermissionError, OSError):
            pass
        return total
