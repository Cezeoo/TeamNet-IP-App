"""
TeamNet - IPv4/IPv6 Address Application
DEVASC Project Activities 3 and 4

Shows a network technician this computer's local LAN address and its
public IPv4 and IPv6 addresses, with location, country code, ISP and ASN.

Files:
  api.py      - gets the data (REST APIs + local address, no printing)
  display.py  - prints the dashboard (no internet calls)
  export.py   - saves results to a CSV log
  ip_app.py   - this file, ties them together
  tests/      - automated tests, run by GitHub Actions on every push

Run:
  pip install -r requirements.txt
  python ip_app.py              show the dashboard
  python ip_app.py --csv        also save the results to ip_log.csv
  python ip_app.py --csv my.csv save to a different file
"""

import argparse

from api import IPV4_URL, IPV6_URL, get_ip_details, get_local_ip, get_public_ip
from display import print_dashboard
from export import CSV_FILE, save_csv


def collect():
    """Get the local IP and both public IPs with their details."""
    local_ip = get_local_ip()
    results = []
    for label, url in (("Public IPv4", IPV4_URL), ("Public IPv6", IPV6_URL)):
        ip = get_public_ip(url)
        details = get_ip_details(ip) if ip else {}
        results.append((label, ip, details))
    return local_ip, results


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="TeamNet IP dashboard for network technicians")
    parser.add_argument("--csv", nargs="?", const=CSV_FILE, metavar="FILE",
                        help=f"save the results to a CSV file (default: {CSV_FILE})")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    print("Fetching IP information...")

    local_ip, results = collect()

    if all(ip is None for _, ip, _ in results):
        print("Could not get any public IP. Check your internet connection.")
    print_dashboard(results, local_ip)

    if args.csv:
        count = save_csv(results, local_ip, args.csv)
        print(f"Saved {count} rows to {args.csv}")


if __name__ == "__main__":
    main()
