"""
Browser-Cache Scanner
Findet Cache, Cookies, History von Chrome, Firefox, Brave, etc.
"""
import os
import glob
from pathlib import Path
from .base_scanner import BaseScanner


class BrowserCacheScanner(BaseScanner):
    """Scannt Browser-Caches."""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.name = "Browser-Cache"
        self.icon = "🌐"
        self.description = "Chrome, Firefox, Brave, Chromium"
        self.respect_privacy = config.get("respect_privacy", True) if config else True
    
    def scan(self) -> dict:
        items = []
        
        browsers = {
            "Chrome": Path.home() / ".config/google-chrome",
            "Chromium": Path.home() / ".config/chromium",
            "Brave": Path.home() / ".config/BraveSoftware",
            "Firefox": Path.home() / ".mozilla/firefox",
        }
        
        for browser_name, profile_dir in browsers.items():
            if not profile_dir.exists():
                continue
            
            # Cache-Verzeichnis
            cache_items = self._scan_browser_cache(browser_name, profile_dir)
            items.extend(cache_items)
            
            # Code-Cache (kompierte JS)
            code_cache = self._scan_code_cache(browser_name, profile_dir)
            items.extend(code_cache)
        
        return {
            "name": self.name,
            "icon": self.icon,
            "items": items
        }
    
    def _scan_browser_cache(self, browser: str, profile_dir: Path) -> list:
        """Scannt den Cache eines Browsers."""
        items = []
        
        cache_paths = [
            profile_dir / "Default/Cache",
            profile_dir / "Default/Cache/Cache_Data",
            profile_dir / "Profile */Cache",
        ]
        
        for cache_path in cache_paths:
            for path in glob.glob(str(cache_path)):
                p = Path(path)
                if p.exists():
                    size = self._get_dir_size(p)
                    if size > 10 * 1024**2:  # > 10MB
                        items.append({
                            "path": str(p),
                            "size": size,
                            "category": f"{browser}-Cache",
                            "description": "Gecachte Webseiten & Medien"
                        })
        
        return items
    
    def _scan_code_cache(self, browser: str, profile_dir: Path) -> list:
        """Scannt den Code-Cache (kompiliertes JavaScript)."""
        items = []
        
        code_cache_paths = [
            profile_dir / "Default/Code Cache",
            profile_dir / "Profile */Code Cache",
        ]
        
        for path in code_cache_paths:
            for resolved in glob.glob(str(path)):
                p = Path(resolved)
                if p.exists():
                    size = self._get_dir_size(p)
                    if size > 5 * 1024**2:
                        items.append({
                            "path": str(p),
                            "size": size,
                            "category": f"{browser}-CodeCache",
                            "description": "Kompilierte JavaScript-Dateien"
                        })
        
        return items
    
    def _get_dir_size(self, path: Path) -> int:
        total = 0
        try:
            for entry in path.rglob("*"):
                if entry.is_file():
                    total += entry.stat().st_size
        except (PermissionError, OSError):
            pass
        return total
