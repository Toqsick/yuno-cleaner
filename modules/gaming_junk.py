"""
Gaming-Junk Scanner
Findet Steam-Cache, Shader-Cache, Crash-Dumps, etc.
"""
import os
from pathlib import Path
from .base_scanner import BaseScanner


class GamingJunkScanner(BaseScanner):
    """Scannt Gaming-bezogenen Junk."""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.name = "Gaming-Junk"
        self.icon = "🎮"
        self.description = "Steam-Cache, Shader-Cache, Crash-Dumps"
    
    def scan(self) -> dict:
        items = []
        
        # Steam
        items.extend(self._scan_steam())
        
        # Epic Games
        items.extend(self._scan_epic())
        
        # GOG
        items.extend(self._scan_gog())
        
        # System-weite Shader-Cache (Mesa, NVIDIA)
        items.extend(self._scan_shader_cache())
        
        return {
            "name": self.name,
            "icon": self.icon,
            "items": items
        }
    
    def _scan_steam(self) -> list:
        """Scannt Steam-bezogenen Junk."""
        items = []
        
        # Steam-Cache
        steam_cache = Path.home() / ".steam/steam/appcache"
        if steam_cache.exists():
            size = self._get_dir_size(steam_cache)
            if size > 10 * 1024**2:
                items.append({
                    "path": str(steam_cache),
                    "size": size,
                    "category": "Steam-Cache",
                    "description": "Steam-App-Cache"
                })
        
        # Steam-Download-Cache
        downloading = Path("/mnt/DATA/Programme/Steam/steamapps/downloading")
        if downloading.exists():
            size = self._get_dir_size(downloading)
            if size > 1:
                items.append({
                    "path": str(downloading),
                    "size": size,
                    "category": "Steam-Downloads",
                    "description": "Unvollständige Downloads"
                })
        
        # Steam-Shader-Cache (kann riesig werden!)
        shadercache = Path("/mnt/DATA/Programme/Steam/steamapps/shadercache")
        if shadercache.exists():
            size = self._get_dir_size(shadercache)
            if size > 100 * 1024**2:  # > 100MB
                items.append({
                    "path": str(shadercache),
                    "size": size,
                    "category": "Steam-Shader",
                    "description": "GPU-Shader-Cache"
                })
        
        # Steam-Logs
        steam_logs = Path.home() / ".steam/steam/logs"
        if steam_logs.exists():
            size = self._get_dir_size(steam_logs)
            if size > 50 * 1024**2:
                items.append({
                    "path": str(steam_logs),
                    "size": size,
                    "category": "Steam-Logs",
                    "description": "Steam-Logdateien"
                })
        
        return items
    
    def _scan_epic(self) -> list:
        """Scannt Epic Games Launcher."""
        items = []
        
        epic_cache = Path.home() / ".config/Epic/Cache"
        if epic_cache.exists():
            size = self._get_dir_size(epic_cache)
            if size > 10 * 1024**2:
                items.append({
                    "path": str(epic_cache),
                    "size": size,
                    "category": "Epic-Cache",
                    "description": "Epic Games Cache"
                })
        
        return items
    
    def _scan_gog(self) -> list:
        """Scannt GOG Galaxy."""
        items = []
        
        gog_cache = Path.home() / ".config/GOG.com/Galaxy/cache"
        if gog_cache.exists():
            size = self._get_dir_size(gog_cache)
            if size > 10 * 1024**2:
                items.append({
                    "path": str(gog_cache),
                    "size": size,
                    "category": "GOG-Cache",
                    "description": "GOG Galaxy Cache"
                })
        
        return items
    
    def _scan_shader_cache(self) -> list:
        """Scannt system-weite Shader-Caches."""
        items = []
        
        # Mesa Shader Cache
        mesa_cache = Path.home() / ".cache/mesa_shader_cache"
        if mesa_cache.exists():
            size = self._get_dir_size(mesa_cache)
            if size > 100 * 1024**2:
                items.append({
                    "path": str(mesa_cache),
                    "size": size,
                    "category": "Mesa-Shader",
                    "description": "Mesa GPU Shader-Cache"
                })
        
        # NVIDIA Shader Cache
        nvidia_cache = Path.home() / ".cache/nvidia"
        if nvidia_cache.exists():
            size = self._get_dir_size(nvidia_cache)
            if size > 100 * 1024**2:
                items.append({
                    "path": str(nvidia_cache),
                    "size": size,
                    "category": "NVIDIA-Shader",
                    "description": "NVIDIA Shader-Cache"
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
