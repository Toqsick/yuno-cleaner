"""
Große-Dateien Scanner — Findet die Plattenfresser (OPTIMIERT)
"""
import os
from pathlib import Path
from .base_scanner import BaseScanner


class LargeFilesScanner(BaseScanner):
    """Findet große Dateien auf der Festplatte."""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.name = "Große Dateien"
        self.icon = "🐘"
        self.description = "Top-N größte Dateien finden"
        self.min_size = config.get("min_size", 100 * 1024 * 1024)  # 100 MB
        self.top_n = config.get("top_n", 50)
        self.max_depth = config.get("max_depth", 8)  # Max Scan-Tiefe
        self.skip_hidden = config.get("skip_hidden", True)
    
    def scan(self) -> dict:
        items = []
        
        paths = self.config.get("paths", [str(Path.home()), "/mnt/DATA"])
        all_files = []
        
        for scan_path in paths:
            if not os.path.exists(scan_path):
                continue
            
            try:
                found = self._scan_path_fast(Path(scan_path), current_depth=0)
                all_files.extend(found)
            except Exception:
                continue
        
        # Top N nach Größe sortieren
        all_files.sort(key=lambda x: x[1], reverse=True)
        
        for filepath, size in all_files[:self.top_n]:
            items.append({
                "path": str(filepath),
                "size": size,
                "category": "Große Datei",
                "description": f"Datei > {self._human_min_size()}"
            })
        
        return {
            "name": self.name,
            "icon": self.icon,
            "items": items
        }
    
    def _scan_path_fast(self, path: Path, current_depth: int) -> list:
        """Schneller rekursiver Scan mit Tiefe-Limit."""
        results = []
        
        if current_depth > self.max_depth:
            return results
        
        try:
            for entry in path.iterdir():
                try:
                    # Hidden skip
                    if self.skip_hidden and entry.name.startswith("."):
                        continue
                    
                    if entry.is_symlink():
                        continue
                    
                    if entry.is_file():
                        size = entry.stat().st_size
                        if size >= self.min_size:
                            results.append((entry, size))
                    
                    elif entry.is_dir(follow_symlinks=False):
                        # Rekursiv, aber schmaler
                        if entry.name in ("node_modules", "__pycache__", "venv", ".git", "proc", "sys", "dev"):
                            continue
                        results.extend(self._scan_path_fast(entry, current_depth + 1))
                
                except (OSError, PermissionError):
                    continue
        
        except (OSError, PermissionError):
            pass
        
        return results
    
    def _human_min_size(self) -> str:
        size = self.min_size
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.0f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
