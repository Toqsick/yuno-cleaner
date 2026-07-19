# 🧹 Yuno Cleaner — Linux System Cleaner

> *"Safety first, kawaii second!"* — Yuno (≧◡≦)♥

Ein schlanker, sicherer System-Cleaner für Linux/ZorinOS mit Fokus auf:
- 🛡️ **Safety-First**: Immer Dry-Run, nie automatisch löschen
- 🔍 **Transparent**: Zeigt EXAKT was gelöscht wird (Pfad + Größe)
- ⚡ **Schnell**: Parallele Scans, optimierte Rekursion
- 🎨 **Kawaii**: Hübsche Terminal-UI mit `rich`
- 🤖 **Hermes-fähig**: Als Skill nutzbar

## Features

| Modul | Was wird gesäubert | Status |
|-------|-------------------|--------|
| 🗑️ **System-Junk** | APT-Cache, Logs, Thumbnails, Crash-Dumps | ✅ |
| 🌐 **Browser-Cache** | Chrome, Chromium, Brave, Firefox Cache | ✅ |
| 🎮 **Gaming-Junk** | Steam-Cache, Shader-Cache, Download-Cache | ✅ |
| 📑 **Duplikat-Finder** | Hash-basierte Duplikat-Erkennung (parallel) | ✅ |
| 🐘 **Große Dateien** | Top-N Plattenfresser finden | ✅ |
| ⏰ **Auto-Cron** | Wöchentlicher Dry-Run als Cronjob | ✅ |

## Schnellstart

```bash
# 1. Abhängigkeiten installieren (rich + psutil)
pip install --user rich psutil  # oder: sudo apt install python3-rich python3-psutil

# 2. Ins Verzeichnis wechseln
cd ~/yuno-cleaner

# 3. Ersten Scan starten (Dry-Run, zeigt nur was gefunden wurde)
python3 yuno_cleaner.py scan
```

## CLI-Befehle

### 🔍 Scan (Analyse — nichts wird gelöscht!)

```bash
# Alles scannen
python3 yuno_cleaner.py scan

# Nur bestimmte Kategorien
python3 yuno_cleaner.py scan --category system      # System-Junk
python3 yuno_cleaner.py scan --category browser     # Browser-Cache
python3 yuno-cleaner.py scan --category gaming      # Gaming-Junk
python3 yuno-cleaner.py scan --category large       # Große Dateien
python3 yuno-cleaner.py scan --category duplicates  # Duplikate
```

### 🧹 Clean (Aufräumen — mit Bestätigung!)

```bash
# Alles aufräumen (fragt nach "JA"-Bestätigung + erstellt Backup)
python3 yuno_cleaner.py clean

# Ohne Backup
python3 yuno_cleaner.py clean --no-backup

# Nur eine Kategorie
python3 yuno_cleaner.py clean --category system
```

**⚠️ Achtung:** `clean` erstellt ein Backup nach `~/.yuno-cleaner/backups/` und
fragt explizit nach Bestätigung. Nix geht verloren ohne dein Ok!

### 📊 Status

```bash
# System-Status anzeigen (Platte, RAM, CPU)
python3 yuno_cleaner.py status
```

### ⏰ Auto-Cron

```bash
# Wöchentlichen Auto-Scan einrichten (Sonntag 3 Uhr, nur Dry-Run)
python3 yuno_cleaner.py schedule weekly

# Alternativ: täglich oder monatlich
python3 yuno_cleaner.py schedule daily
python3 yuno_cleaner.py schedule monthly
```

Der Cronjob läuft automatisch und loggt nach `/tmp/yuno-cleaner.log`.
Er macht **nur Dry-Run** — nie automatisches Löschen!

## Konfiguration

`config/default.json`:

```json
{
  "system_junk": {
    "enabled": true,
    "whitelist": [
      "~/.ssh/",
      "~/.gnupg/",
      "~/.config/",
      "~/.local/share/Steam/steamapps/common/"
    ],
    "max_log_age_days": 30,
    "keep_last_kernels": 2
  },
  "browser_cache": {
    "enabled": true,
    "respect_privacy": true,
    "clear_cookies": false,
    "clear_history": false,
    "clear_passwords": false
  },
  "gaming_junk": {
    "enabled": true,
    "keep_shader_cache": false,
    "keep_download_cache": false
  },
  "duplicates": {
    "enabled": false,
    "min_size": 1048576,
    "hash_algo": "sha256",
    "max_workers": 4,
    "paths": ["/mnt/DATA", "/home/bratan"]
  },
  "large_files": {
    "enabled": true,
    "min_size": 104857600,
    "top_n": 50,
    "paths": ["/mnt/DATA", "/home/bratan"]
  }
}
```

Erstelle `config/user.json` um Werte zu überschreiben — `default.json`
wird nie angefasst.

## Beispiel-Ausgabe

```
╭──────────────────────────────────────────────────────────────────────╮
│ Yuno Cleaner — Dein Linux System-Cleaner                             │
│ Safety first, kawaii second! (≧◡≦)♥                                  │
╰──────────────────────────────────────────────────────────────────────╯

🔍 SCAN (Dry-Run)
Kategorien: all

🔍 Scanne: System-Junk
  ✓ 13 Elemente gefunden (1.0 GB)

🔍 Scanne: Browser-Cache
  ○ Nichts gefunden

📊 GESAMT GEFUNDEN: 1.0 GB

                             🗑️ System-Junk (1.0 GB)
╭──────────┬──────────────────────────────────────┬──────────────╮
│    Größe │ Pfad                                 │ Kategorie    │
├──────────┼──────────────────────────────────────┼──────────────┤
│ 728.2 MB │ /var/log/journal/                    │ System-Logs  │
│ 208.4 MB │ /home/bratan/.cache/thumbnails       │ Thumbnails   │
│  22.5 MB │ /var/cache/apt/archives/...          │ APT-Cache    │
╰──────────┴──────────────────────────────────────┴──────────────╯

1 Kategorien, 13 Elemente, 1.0 GB
```

## Sicherheit

| Feature | Erklärung |
|---------|-----------|
| **Dry-Run Default** | `scan` zeigt nur was gefunden wurde, löscht nie |
| **Backup** | Vor `clean` wird automatisch ein Backup erstellt |
| **Whitelist** | `~/.ssh/`, `~/.config/`, Steam-Installationen sind geschützt |
| **Bestätigung** | `clean` verlangt explizites "JA" |
| **Cron = Dry-Run** | Auto-Scan löscht niemals automatisch |

## Abhängigkeiten

- Python 3.10+
- `rich` (Terminal-UI)
- `psutil` (System-Info)

```bash
# Installation
pip install rich psutil

# Oder unter Debian/Ubuntu/ZorinOS:
sudo apt install python3-rich python3-psutil
```

## Projektstruktur

```
yuno-cleaner/
├── yuno_cleaner.py         ← Haupteinstieg
├── modules/
│   ├── base_scanner.py     ← Abstrakte Basisklasse
│   ├── system_junk.py      ← APT, Logs, Thumbnails
│   ├── browser_cache.py    ← Chrome, Firefox, Brave
│   ├── gaming_junk.py      ← Steam, Shader-Cache
│   ├── duplicate_finder.py ← Hash-basierte Duplikate
│   └── large_files.py      ← Top-N große Dateien
├── ui/
│   └── tui.py              ← rich-basierte UI
├── utils/
│   ├── safety.py           ← Dry-Run, Backups, Löschen
│   └── humanize.py         ← Bytes → GB/MB
├── config/
│   └── default.json        ← Standard-Konfiguration
├── requirements.txt
└── README.md               ← Diese Datei
```

## Roadmap

- [x] MVP: Scanner + TUI + Dry-Run
- [x] Erweitert: Duplikate + Große Dateien + Cron
- [ ] Hermes-Skill Integration
- [ ] GUI-Version (GTK/Qt)
- [ ] Mehrsprachig (DE/EN)
- [ ] Snap/Flatpak-Cache Cleaner
- [ ] Old-Kernel Entferner
- [ ] Browser-Profile Manager

## Lizenz

MIT — Mach damit was du willst, aber lass es Yuno-Style bleiben! (≧◡≦)♥
