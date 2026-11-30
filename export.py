"""
export.py - Save results to a CSV log (new in Project Activity 4)

Each run adds rows to a CSV file (ip_log.csv by default), one row per
address, with the date and time. Technicians can open the file in
Excel or Google Sheets and attach it to a support ticket.

If the file does not exist yet, the header row is written first.
"""

import csv
import os
from datetime import datetime

CSV_FILE = "ip_log.csv"

# Column order in the CSV. "key" is the ipapi.co field name.
COLUMNS = [
    ("timestamp", "Timestamp"),
    ("label", "Type"),
    ("ip", "Address"),
    ("city", "City"),
    ("region", "Region"),
    ("country_name", "Country"),
    ("country_code", "Country code"),
    ("org", "ISP"),
    ("asn", "ASN"),
    ("note", "Note"),
]


def build_rows(results, local_ip=None, now=None):
    """
    Turn the app's results into a list of dictionaries, one per CSV row.
    `now` can be passed in by the tests so the timestamp is predictable.
    """
    stamp = (now or datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    if local_ip:
        rows.append({"timestamp": stamp, "label": "Local LAN IP", "ip": local_ip})
    for label, ip, details in results:
        row = {"timestamp": stamp, "label": label, "ip": ip or ""}
        if ip is None:
            row["note"] = "Not available on this network"
        elif details.get("error"):
            row["note"] = details.get("reason", "")
        else:
            for key, _ in COLUMNS[3:9]:
                row[key] = details.get(key, "")
        rows.append(row)
    return rows


def save_csv(results, local_ip=None, filename=CSV_FILE, now=None):
    """Append this run's rows to the CSV file. Returns how many rows were added."""
    rows = build_rows(results, local_ip, now)
    new_file = not os.path.exists(filename) or os.path.getsize(filename) == 0
    with open(filename, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow([title for _, title in COLUMNS])
        for row in rows:
            writer.writerow([row.get(key, "") for key, _ in COLUMNS])
    return len(rows)
