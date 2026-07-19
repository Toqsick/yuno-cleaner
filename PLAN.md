# 🧹 Yuno Cleaner — Projektplan

Ein Linux-System-Cleaner im Yuno-Stil (kawaii, sicher, transparent) als TUI-Tool.

## Ziel

CCleaner-ähnliche Funktionalität für Linux/ZorinOS, aber:
- 🛡️ Safety-First (immer Dry-Run, nie automatisch löschen)
- 🔍 Transparent (zeigt EXAKT was gelöscht wird)
- ⚡ Schnell (parallele Scans)
- 🎨 Yuno-Stil (kawaii Terminal-UI mit rich/textual)
- 🤖 Hermes-Integration (als Skill nutzbar)

## Features (MVP → Vollversion)

### Phase 1: MVP (1 Woche)
- [ ] System-Junk Scanner (APT-Cache, Logs, Thumbnails)
- [ ] Browser-Cache Scanner (Chrome, Firefox, Chromium)
- [ ] Gaming-Junk Scanner (Steam-Cache, Shader-Cache)
- [ ] TUI mit rich (Listen, Fortschrittsbalken, Farben)
- [ ] Dry-Run Mode (zeigt was gelöscht würde)
- [ ] Konfiguration (JSON: was erlaubt/verboten)

### Phase 2: Erweitert (1 Woche)
- [ ] Duplikat-Finder (Hash-basiert)
- [ ] Große-Dateien-Finder
- [ ] Leere-Ordner-Finder
- [ ] System-Info (Plattenbelegung, RAM, CPU)
- [ ] Autostart-Verwaltung
- [ ] Cron-Integration (automatisches Cleanup)

### Phase 3: Polish (3-5 Tage)
- [ ] Mehrsprachig (DE/EN)
- [ ] Hermes-Skill-Integration
- [ ] Logging & Berichte
- [ ] Backup vor Löschen (optional)
- [ ] GUI-Version (optional, GTK/Qt)

## Architektur

```
yuno-cleaner/
├── yuno_cleaner.py          ← Haupteinstieg (TUI)
├── modules/
│   ├── __init__.py
│   ├── base_scanner.py      ← Abstrakte Basisklasse
│   ├── system_junk.py       ← APT, Kernels, Logs, Thumbnails
│   ├── browser_cache.py     ← Chrome, Firefox, Chromium, Brave
│   ├── gaming_junk.py       ← Steam, Epic, GOG, Itch.io
│   ├── package_managers.py  ← Flatpak, Snap, AppImage
│   ├── duplicate_finder.py  ← Hash-basierte Duplikatsuche
│   ├── large_files.py       ← Top-100 größte Dateien
│   └── disk_analyzer.py     ← Baum-Analyse (ncdu-artig)
├── ui/
│   ├── __init__.py
│   ├── tui.py               ← rich-basierte UI
│   ├── tables.py            ← Tabellen-Formatierer
│   └── progress.py          ← Fortschrittsbalken
├── utils/
│   ├── __init__.py
│   ├── safety.py            ← Dry-Run, Backups, Whitelist
│   ├── system.py            ← System-Info, Plattenbelegung
│   └── humanize.py          ← Bytes → GB/MB
├── config/
│   ├── default.json         ← Standard-Konfiguration
│   └── user.json            ← User-Overrides
├── tests/
│   └── test_scanners.py
├── README.md
├── requirements.txt
└── setup.py
```

## Technologie-Stack

| Komponente | Tool | Grund |
|------------|------|-------|
| TUI | `rich` + `textual` | Schöne Terminal-UI, einfach |
| CLI | `click` oder `argparse` | Befehlszeilen-Interface |
| Config | `json` + `pydantic` | Validierung |
| Parallel | `asyncio` + `aiofiles` | Schnelle Scans |
| Hashing | `hashlib` (blake3 optional) | Duplikat-Erkennung |
| Tests | `pytest` | Qualität |

## Sicherheits-Konzepte

### 1. Dry-Run (Standard)
```python
# Jede Lösch-Aktion zeigt erst was sie tun WÜRDE
# User muss explizit --execute setzen
```

### 2. Whitelist
```json
{
  "never_delete": [
    "~/.ssh/",
    "~/.config/",
    "~/.local/share/Steam/steamapps/common/"
  ]
}
```

### 3. Backup vor Löschen
```python
# Optional: In ~/.yuno-cleaner/backups/ verschieben statt löschen
# Nach 30 Tagen automatisch aufräumen
```

### 4. Root-Check
```python
# System-Cache braucht sudo
# User-Cache läuft ohne sudo
# Klare Trennung in der UI
```

## CLI-Interface

```bash
# Analyse (Dry-Run, zeigt nur was gefunden wurde)
yuno-cleaner scan
yuno-cleaner scan --category system
yuno-cleaner scan --category browser --browser chrome

# Cleanup (mit Bestätigung)
yuno-cleaner clean --dry-run
yuno-cleaner clean --execute

# Duplikate finden
yuno-cleaner duplicates /mnt/DATA

# Große Dateien
yuno-cleaner large-files --min-size 1G --top 50

# System-Info
yuno-cleaner status

# Automatisierung
yuno-cleaner schedule --weekly
yuno-cleaner schedule --disable
```

## Hermes-Skill-Integration

```yaml
# In Hermes config als Skill registrieren
skills:
  - yuno-cleaner
```

```
User: "Yuno, räum mein System auf"
Yuno: "Ich habe 2.3 GB Junk gefunden:
       - 1.1 GB APT-Cache
       - 800 MB Thumbnails
       - 400 MB alte Logs
       Soll ich aufräumen? (dry-run zuerst zeigen)"
```

## Zeitplan

| Phase | Dauer | Deliverable |
|-------|-------|-------------|
| Planung | 1 Tag | Dieses Dokument + Architektur |
| MVP Core | 3 Tage | Scanner + TUI + Dry-Run |
| MVP Module | 3 Tage | System + Browser + Gaming |
| Erweitert | 5 Tage | Duplikate + Große Dateien + Cron |
| Polish | 3 Tage | Tests + Doku + Hermes-Integration |
| **Gesamt** | **~2 Wochen** | **Voll funktionsfähiger Cleaner** |

## Vergleich mit existierenden Tools

| Feature | BleachBit | Stacer | Yuno Cleaner |
|---------|-----------|--------|--------------|
| GUI | ✅ GTK | ✅ Qt | ✅ TUI (rich) |
| CLI | ✅ | ❌ | ✅ |
| Dry-Run | ⚠️ teilweise | ❌ | ✅ zentral |
| Duplikate | ❌ | ❌ | ✅ |
| Gaming-Fokus | ❌ | ❌ | ✅ |
| Hermes-Integration | ❌ | ❌ | ✅ |
| Auto-Cleanup | ❌ | ❌ | ✅ Cron |
| Safety-First | ⚠️ | ⚠️ | ✅ |

## Nächste Schritte

1. **Heute**: Diesen Plan finalisieren
2. **Morgen**: Projekt-Setup (Ordnerstruktur, requirements.txt)
3. **Tag 3-5**: MVP Core (Base-Scanner + TUI)
4. **Tag 6-8**: Module implementieren
5. **Tag 9-12**: Erweiterte Features
6. **Tag 13-15**: Polish + Hermes-Integration

## Offene Fragen

- Soll es ein Hermes-Skill werden oder standalone?
- GUI später mit GTK (GNOME) oder Qt (KDE)?
- Soll es System-weit installierbar sein (pip/apt)?
