"""
Smoke tests - the basics that must always work.

These were added together with the GitHub Actions pipeline, BEFORE the new
features, so the pipeline had something to check from day one. They only
use functions that already existed in Project Activity 3.
"""

from unittest.mock import MagicMock, patch

import api
import display


def test_urls_point_to_ipify_and_ipapi():
    """TC-00a: the app still uses the right APIs."""
    assert "api.ipify.org" in api.IPV4_URL
    assert "api6.ipify.org" in api.IPV6_URL
    assert "ipapi.co" in api.DETAILS_URL


@patch("api.requests.get")
def test_details_happy_path(mock_get):
    """TC-00b: a normal ipapi.co reply comes back unchanged."""
    reply = MagicMock(status_code=200)
    reply.json.return_value = {"ip": "8.8.8.8", "asn": "AS15169"}
    mock_get.return_value = reply
    assert api.get_ip_details("8.8.8.8")["asn"] == "AS15169"


def test_dashboard_prints_title(capsys):
    """TC-00c: the dashboard prints its title and handles a missing IPv6."""
    display.print_dashboard([("Public IPv6", None, {})])
    out = capsys.readouterr().out
    assert "NETWORK TECHNICIAN IP DASHBOARD" in out
    assert "Not available on this network" in out
