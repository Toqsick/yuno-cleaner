"""
Humanize — Bytes in lesbare Größen umrechnen
"""

def human_size(size_bytes: int) -> str:
    """Konvertiert Bytes in menschlich lesbare Größe."""
    if size_bytes == 0:
        return "0 B"
    
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(size_bytes) < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    
    return f"{size_bytes:.1f} PB"


def human_count(count: int) -> str:
    """Formatiert große Zahlen lesbar."""
    if count < 1000:
        return str(count)
    elif count < 1000000:
        return f"{count / 1000:.1f}k"
    else:
        return f"{count / 1000000:.1f}M"
