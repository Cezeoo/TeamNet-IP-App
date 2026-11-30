"""
Tests for display.py, export.py and ip_app.py

display tests use pytest's `capsys`, which captures what was printed
so we can check it. export tests use `tmp_path`, a throwaway folder,
so no real files are left behind.
"""

import csv
from datetime import datetime
from unittest.mock import patch

import display
import export
import ip_app

DETAILS = {"city": "Pasig City", "region": "Metro Manila", "country_name": "Philippines",
           "country_code": "PH", "org": "ComClark Network & Technology Corp", "asn": "AS17639"}
RESULTS = [("Public IPv4", "136.158.57.5", DETAILS), ("Public IPv6", None, {})]
NOW = datetime(2026, 12, 1, 9, 30, 0)


# ---------- display ----------

def test_dashboard_shows_all_sections(capsys):
    """TC-11: the dashboard prints the LAN IP, IPv4 details and the IPv6 'not available' line."""
    display.print_dashboard(RESULTS, "192.168.1.5")
    out = capsys.readouterr().out
    assert "[ Local LAN IP ]" in out
    assert "192.168.1.5 (private)" in out
    assert "ComClark" in out and "AS17639" in out
    assert "Not available on this network" in out


def test_dashboard_shows_retry_count(capsys):
    """TC-12: when all retries fail, the technician sees how many times we tried."""
    failed = [("Public IPv4", "136.158.57.5", {"error": True, "reason": "Lookup limit reached.", "attempts": 3})]
    display.print_dashboard(failed, None)
    out = capsys.readouterr().out
    assert "tried 3 times" in out
    assert "Not connected to a network" in out


def test_describe_local_ip():
    """TC-13: LAN addresses get the right label."""
    assert display.describe_local_ip("10.0.0.7") == "private"
    assert display.describe_local_ip("127.0.0.1").startswith("loopback")


# ---------- export ----------

def test_csv_new_file_has_header_and_rows(tmp_path):
    """TC-14: first export creates the file with a header row, then one row per address."""
    path = tmp_path / "log.csv"
    count = export.save_csv(RESULTS, "192.168.1.5", str(path), now=NOW)
    rows = list(csv.reader(path.open(encoding="utf-8")))
    assert count == 3
    assert rows[0][0] == "Timestamp"
    assert rows[1][1:3] == ["Local LAN IP", "192.168.1.5"]
    assert rows[2][2] == "136.158.57.5" and rows[2][8] == "AS17639"
    assert rows[3][9] == "Not available on this network"


def test_csv_appends_without_second_header(tmp_path):
    """TC-15: running twice adds rows to the same file and doesn't repeat the header."""
    path = tmp_path / "log.csv"
    export.save_csv(RESULTS, None, str(path), now=NOW)
    export.save_csv(RESULTS, None, str(path), now=NOW)
    rows = list(csv.reader(path.open(encoding="utf-8")))
    assert len(rows) == 1 + 2 + 2
    assert sum(1 for r in rows if r[0] == "Timestamp") == 1


def test_csv_records_api_error(tmp_path):
    """TC-16: if details failed, the reason goes in the Note column."""
    path = tmp_path / "log.csv"
    failed = [("Public IPv4", "136.158.57.5", {"error": True, "reason": "Lookup limit reached."})]
    export.save_csv(failed, None, str(path), now=NOW)
    rows = list(csv.reader(path.open(encoding="utf-8")))
    assert rows[1][9] == "Lookup limit reached."


# ---------- whole app ----------

def test_app_with_csv_flag(tmp_path, capsys):
    """TC-17: `python ip_app.py --csv FILE` shows the dashboard and saves the file."""
    path = tmp_path / "out.csv"
    with patch("ip_app.collect", return_value=("192.168.1.5", RESULTS)):
        ip_app.main(["--csv", str(path)])
    out = capsys.readouterr().out
    assert "TEAMNET" in out
    assert "Saved 3 rows" in out
    assert path.exists()


def test_app_offline_message(capsys):
    """TC-18: no internet at all -> one clear message, no crash."""
    offline = [("Public IPv4", None, {}), ("Public IPv6", None, {})]
    with patch("ip_app.collect", return_value=(None, offline)):
        ip_app.main([])
    assert "Check your internet connection" in capsys.readouterr().out
