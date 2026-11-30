"""
api.py - Getting the data (owner: Gavin Adrian Santos)

Gets this computer's IP addresses and the details for each public one.
These functions never print anything, so display.py can format the
results however it likes, and the tests can check them without a screen.

APIs used (free, no API key):
  - ipify    https://www.ipify.org  -> public IPv4 (api.ipify.org) or IPv6 (api6.ipify.org)
  - ipapi.co https://ipapi.co       -> location, ISP and ASN for one IP
                                       (free limit: about 1,000 lookups a day)

Why two APIs? ipapi.co/json/ on its own only returns ONE address, whichever
one the connection happens to use. ipify lets us ask for IPv4 and IPv6 separately.

New in Project Activity 4:
  - get_local_ip()   shows the computer's private LAN address (e.g. 192.168.1.5)
  - automatic retry  get_ip_details() waits and tries again when ipapi.co
                     says we are going too fast, or the connection drops
"""

import socket
import time

import requests

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
IPV4_URL = "https://api.ipify.org?format=json"     # answers over IPv4 only
IPV6_URL = "https://api6.ipify.org?format=json"    # answers over IPv6 only
DETAILS_URL = "https://ipapi.co/{ip}/json/"        # {ip} is replaced with the address

TIMEOUT = 8        # seconds to wait before giving up on one API call
RETRIES = 3        # how many times to try ipapi.co before giving up
RETRY_WAIT = 5     # seconds to wait after the 1st failure (then 4, then 6...)

# ipapi.co sometimes blocks the default "python-requests" name, so we send our own.
HEADERS = {"User-Agent": "TeamNet-IP-App/2.0 (student project)"}


# ---------------------------------------------------------------------------
# Local (LAN) address - new feature
# ---------------------------------------------------------------------------
def get_local_ip():
    """
    Find this computer's private address on the local network.

    How it works: we open a UDP socket "towards" 8.8.8.8 and ask the
    operating system which of our addresses it would use. UDP does not
    need a handshake, so no packet is actually sent.
    Returns the IP as text, or None if the computer has no network.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return None


# ---------------------------------------------------------------------------
# Public addresses
# ---------------------------------------------------------------------------
def get_public_ip(url):
    """
    Ask ipify for our public address.
    Returns the IP as text, or None if it fails
    (no internet, no IPv6 on this network, timeout, etc.).
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()           # turn HTTP errors (404, 500) into exceptions
        return response.json().get("ip")      # ipify replies {"ip": "x.x.x.x"}
    except (requests.RequestException, ValueError):
        return None                           # ValueError = reply was not JSON


# ---------------------------------------------------------------------------
# Details for one address, with automatic retry - new feature
# ---------------------------------------------------------------------------
def _ask_ipapi(ip):
    """
    Make ONE request to ipapi.co.
    Returns (data, should_retry). should_retry is True only for problems
    that might go away if we wait: rate limits, timeouts, dropped connections.
    """
    try:
        response = requests.get(DETAILS_URL.format(ip=ip), headers=HEADERS, timeout=TIMEOUT)
        if response.status_code == 429:
            return {"error": True, "reason": "Lookup limit reached."}, True
        response.raise_for_status()
        data = response.json()
    except (requests.Timeout, requests.ConnectionError) as e:
        return {"error": True, "reason": f"Could not reach ipapi.co ({e.__class__.__name__})"}, True
    except requests.RequestException as e:
        return {"error": True, "reason": f"ipapi.co returned an error ({e.__class__.__name__})"}, False
    except ValueError:
        return {"error": True, "reason": "ipapi.co did not send back JSON"}, False

    # ipapi.co can also report errors inside a normal reply,
    # e.g. {"error": true, "reason": "RateLimited"}
    if data.get("error"):
        reason = data.get("reason", "Unknown error")
        return {"error": True, "reason": reason}, reason == "RateLimited"
    return data, False


def get_ip_details(ip, retries=RETRIES, wait=RETRY_WAIT, sleep=time.sleep):
    """
    Ask ipapi.co for location, ISP and ASN of one IP, trying up to
    `retries` times. Waits a little longer after each failure
    (2s, then 4s, ...) so we don't hammer the API.

    Always returns a dictionary. If every try failed it contains
    {"error": True, "reason": "...", "attempts": n}.

    `sleep` is passed in so the tests can skip the real waiting.
    """
    for attempt in range(1, retries + 1):
        data, should_retry = _ask_ipapi(ip)
        if not data.get("error"):
            return data
        if not should_retry or attempt == retries:
            data["attempts"] = attempt
            return data
        sleep(wait * attempt)
    return data  # not reached, kept so every path returns a dictionary
