"""
Tests für utils/safety.py
SafetyManager mit dry_run=True — kein echtes Löschen, sicher für CI.
"""
import pytest
from pathlib import Path
from utils.safety import SafetyManager


class TestSafetyManagerDryRun:
    """Tests im Dry-Run-Modus (CI-sicher)."""

    @pytest.fixture
    def manager(self):
        return SafetyManager(dry_run=True, create_backups=False)

    def test_dry_run_delete_returns_true(self, manager, tmp_path):
        """Im Dry-Run-Modus soll delete_item True zurückgeben, ohne zu löschen."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("test")

        result = manager.delete_item(str(test_file))

        assert result is True
        # Datei muss noch existieren — Dry-Run löscht nicht!
        assert test_file.exists()

    def test_dry_run_stats(self, manager):
        stats = manager.get_stats()
        assert stats["dry_run"] is True
        assert stats["deleted"] == 0
        assert stats["failed"] == 0

    def test_create_backup_skipped_in_dry_run(self, manager):
        """Im Dry-Run-Modus wird kein Backup erstellt."""
        result = manager.create_backup([{"items": []}])
        assert result is None

    def test_simulate_delete(self, manager):
        assert manager.simulate_delete("/tmp/irrelevant") is True


class TestSafetyManagerRealMode:
    """Tests im echten Modus (mit tmp_path isolation)."""

    @pytest.fixture
    def manager(self):
        return SafetyManager(dry_run=False, create_backups=False)

    def test_real_delete_file(self, manager, tmp_path):
        """Löscht eine Datei tatsächlich."""
        test_file = tmp_path / "disposable.txt"
        test_file.write_text("weg damit")

        result = manager.delete_item(str(test_file))

        assert result is True
        assert not test_file.exists()
        assert manager.get_stats()["deleted"] == 1

    def test_delete_nonexistent_returns_true(self, manager):
        """Nicht-existente Pfade geben True zurück (idempotent)."""
        result = manager.delete_item("/tmp/diesen_pfad_gibt_es_nicht_12345")
        assert result is True

    def test_delete_directory(self, manager, tmp_path):
        """Löscht ein Verzeichnis rekursiv."""
        test_dir = tmp_path / "disposable_dir"
        test_dir.mkdir()
        (test_dir / "inner.txt").write_text("innen")

        result = manager.delete_item(str(test_dir))

        assert result is True
        assert not test_dir.exists()
