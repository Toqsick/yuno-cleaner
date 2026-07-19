"""
Duplikat-Finder — Findet doppelte Dateien per Hash (blake3 oder sha256)
"""
import os
import hashlib
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from .base_scanner import BaseScanner


class DuplicateFinder(BaseScanner):
    """Findet duplizierte Dateien über den gesamten Scan-Pfad."""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.name = "Duplikate"
        self.icon = "📑"
        self.description = "Hash-basierte Duplikat-Erkennung"
        self.min_size = config.get("min_size", 1024 * 1024)  # 1 MB default
        self.hash_algo = config.get("hash_algo", "blake3")  # blake3, sha256, md5
        self.max_workers = config.get("max_workers", 4)
    
    def scan(self) -> dict:
        """Scannt nach Duplikaten."""
        items = []
        
        # Pfade aus Config oder Defaults
        paths = self.config.get("paths", [str(Path.home()), "/mnt/DATA"])
        
        for scan_path in paths:
            if not os.path.exists(scan_path):
                continue
            
            duplicates = self._find_duplicates(scan_path)
            
            for hash_val, file_list in duplicates.items():
                if len(file_list) > 1:
                    # Alle außer dem ersten als "Junk" markieren
                    for dup_file in file_list[1:]:
                        items.append({
                            "path": str(dup_file),
                            "size": dup_file.stat().st_size,
                            "category": "Duplikat",
                            "description": f"Kopie von {file_list[0]}"
                        })
        
        return {
            "name": self.name,
            "icon": self.icon,
            "items": items
        }
    
    def _find_duplicates(self, scan_path: str) -> dict:
        """Findet Duplikate in einem Pfad."""
        files_by_size = defaultdict(list)
        
        # Phase 1: Nach Größe gruppieren
        for root, _, files in os.walk(scan_path):
            for filename in files:
                filepath = Path(root) / filename
                try:
                    if filepath.is_file():
                        size = filepath.stat().st_size
                        if size >= self.min_size:
                            files_by_size[size].append(filepath)
                except (OSError, PermissionError):
                    continue
        
        # Phase 2: Nur Gruppen mit >1 Datei hashen
        duplicates = defaultdict(list)
        
        for size, file_list in files_by_size.items():
            if len(file_list) < 2:
                continue
            
            # Parallel hashen
            with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
                results = list(executor.map(self._hash_file, file_list))
            
            for filepath, file_hash in zip(file_list, results):
                if file_hash:
                    duplicates[file_hash].append(filepath)
        
        # Nur echte Duplikate zurückgeben (mehr als 1 Datei pro Hash)
        return {h: files for h, files in duplicates.items() if len(files) > 1}
    
    def _hash_file(self, filepath: Path) -> str:
        """Berechnet den Hash einer Datei."""
        try:
            if self.hash_algo == "blake3":
                try:
                    import blake3
                    hasher = blake3.blake3()
                except ImportError:
                    hasher = hashlib.blake2b()
            elif self.hash_algo == "sha256":
                hasher = hashlib.sha256()
            else:
                hasher = hashlib.md5()
            
            with open(filepath, "rb") as f:
                while chunk := f.read(65536):  # 64KB chunks
                    hasher.update(chunk)
            
            return hasher.hexdigest()
        
        except (OSError, PermissionError):
            return None
