"""
Tests für utils/humanize.py
Reine Funktionen — ideal für Unit-Tests ohne System-Zugriff.
"""
import pytest
from utils.humanize import human_size, human_count


class TestHumanSize:
    """Test-Suite für human_size()."""

    def test_zero_bytes(self):
        assert human_size(0) == "0 B"

    def test_bytes(self):
        assert human_size(512) == "512.0 B"

    def test_kilobytes(self):
        assert human_size(1024) == "1.0 KB"

    def test_megabytes(self):
        assert human_size(1024 * 1024) == "1.0 MB"

    def test_gigabytes(self):
        assert human_size(1024 ** 3) == "1.0 GB"

    def test_terabytes(self):
        assert human_size(1024 ** 4) == "1.0 TB"

    def test_decimal_value(self):
        # 1.5 MB
        assert human_size(int(1024 * 1024 * 1.5)) == "1.5 MB"

    def test_large_value(self):
        # Petabyte-Bereich
        result = human_size(1024 ** 5)
        assert "PB" in result


class TestHumanCount:
    """Test-Suite für human_count()."""

    def test_small_number(self):
        assert human_count(42) == "42"

    def test_exactly_999(self):
        assert human_count(999) == "999"

    def test_thousands(self):
        assert human_count(1500) == "1.5k"

    def test_million(self):
        assert human_count(2_500_000) == "2.5M"
