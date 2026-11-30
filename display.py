"""
display.py - Output formatting

Prints the IP results as a dashboard for network technicians.
These functions only print. They never call the internet.
To show another ipapi.co field (e.g. "timezone" or "postal"), add one
print line in print_ip_block(). Field list: https://ipapi.co/api/

New in Project Activity 4:
  - a "Local LAN IP" section at the top of the dashboard
  - error messages say how many times the app tried before giving up
"""

import ipaddress

LINE = "=" * 50


def show_value(data, key):
    """Return a field from the API data, or '-' if it is empty."""
    value = data.get(key)
    return value if value not in (None, "") else "-"


def describe_local_ip(ip):
    """Short label for a LAN address, e.g. 'private' for 192.168.x.x."""
    addr = ipaddress.ip_address(ip)
    if addr.is_loopback:
        return "loopback - no network connection"
    if addr.is_private:
        return "private"
    return "public - this computer is connected directly"


def print_local_block(local_ip):
    """Print the Local LAN IP section."""
    print("\n[ Local LAN IP ]")
    if local_ip is None:
        print("  Not connected to a network")
        return
    print(f"  Address      : {local_ip} ({describe_local_ip(local_ip)})")


def print_ip_block(label, ip, details):
    """Print one section (IPv4 or IPv6) of the dashboard."""
    print(f"\n[ {label} ]")
    if ip is None:
        print("  Not available on this network")
        return
    print(f"  Address      : {ip}")
    if details.get("error"):
        tries = details.get("attempts", 1)
        note = f" (tried {tries} times)" if tries > 1 else ""
        print(f"  Details      : unavailable - {details['reason']}{note}")
        return
    print(f"  Location     : {show_value(details, 'city')}, {show_value(details, 'region')}")
    print(f"  Country      : {show_value(details, 'country_name')} ({show_value(details, 'country_code')})")
    print(f"  ISP          : {show_value(details, 'org')}")
    print(f"  ASN          : {show_value(details, 'asn')}")


def print_dashboard(results, local_ip=None):
    """
    results is a list of (label, ip, details) tuples.
    local_ip is the LAN address from api.get_local_ip() (or None).
    """
    print(LINE)
    print("     TEAMNET - NETWORK TECHNICIAN IP DASHBOARD")
    print(LINE)
    print_local_block(local_ip)
    for label, ip, details in results:
        print_ip_block(label, ip, details)
    print("\n" + LINE)
