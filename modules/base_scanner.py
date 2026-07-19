"""
Basisklasse für alle Junk-Scanner
"""
from abc import ABC, abstractmethod
from typing import List, Dict


class BaseScanner(ABC):
    """Abstrakte Basisklasse für alle Scanner."""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.name = "Unbekannter Scanner"
        self.icon = "❓"
        self.description = ""
    
    @abstractmethod
    def scan(self) -> Dict:
        """
        Scannt nach Junk-Dateien.
        
        Returns:
            dict: {
                "name": str,
                "icon": str,
                "items": [
                    {
                        "path": str,
                        "size": int (bytes),
                        "category": str,
                        "description": str (optional)
                    }
                ]
            }
        """
        pass
    
    def is_enabled(self) -> bool:
        """Prüft ob der Scanner aktiviert ist."""
        return self.config.get("enabled", True)
    
    def get_whitelist(self) -> List[str]:
        """Gibt die Whitelist zurück."""
        return self.config.get("whitelist", [])
    
    def is_whitelisted(self, path: str) -> bool:
        """Prüft ob ein Pfad auf der Whitelist steht."""
        for pattern in self.get_whitelist():
            if pattern in path:
                return True
        return False
