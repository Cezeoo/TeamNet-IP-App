"""
Tests for api.py

These tests never use the real internet. We replace requests.get with a
fake ("mock") that returns whatever reply we want. That way the tests give
the same result every time, on any computer and on GitHub Actions, and we
don't use up ipapi.co's daily limit.
"""

from unittest.mock import MagicMock, patch

import requests

import api


def fake_reply(data=None, status=200, bad_json=False):
    """Build a fake requests.Response."""
    reply = MagicMock()
    reply.status_code = status
    if bad_json:
        reply.json.side_effect = ValueError("not JSON")
    else:
        reply.json.return_value = data
    if status >= 400:
        reply.raise_for_status.side_effect = requests.HTTPError(f"HTTP {status}")
    return reply


GOOD_DETAILS = {"ip": "8.8.8.8", "city": "Mountain View", "country_code": "US",
                "org": "GOOGLE", "asn": "AS15169"}


# ---------- get_public_ip ----------

@patch("api.requests.get")
def test_public_ip_success(mock_get):
    """TC-01: ipify answers normally -> we get the address back."""
    mock_get.return_value = fake_reply({"ip": "136.158.57.5"})
    assert api.get_public_ip(api.IPV4_URL) == "136.158.57.5"


@patch("api.requests.get", side_effect=requests.ConnectionError())
def test_public_ip_no_ipv6(mock_get):
    """TC-02: no IPv6 on the network -> None, not a crash."""
    assert api.get_public_ip(api.IPV6_URL) is None


@patch("api.requests.get")
def test_public_ip_bad_json(mock_get):
    """TC-03: ipify sends something that is not JSON -> None."""
    mock_get.return_value = fake_reply(bad_json=True)
    assert api.get_public_ip(api.IPV4_URL) is None


# ---------- get_ip_details + retry ----------

@patch("api.requests.get")
def test_details_success_first_try(mock_get):
    """TC-04: ipapi.co answers on the first try -> no waiting."""
    mock_get.return_value = fake_reply(GOOD_DETAILS)
    waits = []
    data = api.get_ip_details("8.8.8.8", sleep=waits.append)
    assert data["asn"] == "AS15169"
    assert waits == []
    assert mock_get.call_count == 1


@patch("api.requests.get")
def test_retry_after_rate_limit_then_success(mock_get):
    """TC-05: first reply is 429 (too many requests), second works -> data returned after one wait."""
    mock_get.side_effect = [fake_reply({}, status=429), fake_reply(GOOD_DETAILS)]
    waits = []
    data = api.get_ip_details("8.8.8.8", sleep=waits.append)
    assert data["org"] == "GOOGLE"
    assert waits == [2]
    assert mock_get.call_count == 2


@patch("api.requests.get")
def test_retry_on_ratelimited_message(mock_get):
    """TC-06: ipapi.co's own {"error": true, "reason": "RateLimited"} is also retried."""
    mock_get.side_effect = [fake_reply({"error": True, "reason": "RateLimited"}), fake_reply(GOOD_DETAILS)]
    data = api.get_ip_details("8.8.8.8", sleep=lambda s: None)
    assert "error" not in data


@patch("api.requests.get", side_effect=requests.Timeout())
def test_retry_gives_up_after_three_tries(mock_get):
    """TC-07: every try times out -> stops after 3 tries, waits 2s then 4s, reports the error."""
    waits = []
    data = api.get_ip_details("8.8.8.8", sleep=waits.append)
    assert data["error"] is True
    assert data["attempts"] == 3
    assert waits == [2, 4]
    assert mock_get.call_count == 3


@patch("api.requests.get")
def test_no_retry_on_permanent_error(mock_get):
    """TC-08: an error that won't fix itself (e.g. invalid IP) is not retried."""
    mock_get.return_value = fake_reply({"error": True, "reason": "Invalid IP Address"})
    data = api.get_ip_details("not-an-ip", sleep=lambda s: None)
    assert data == {"error": True, "reason": "Invalid IP Address", "attempts": 1}
    assert mock_get.call_count == 1


# ---------- get_local_ip ----------

def test_local_ip_found():
    """TC-09: the computer is on a network -> its LAN address is returned."""
    fake_socket = MagicMock()
    fake_socket.__enter__.return_value.getsockname.return_value = ("192.168.1.5", 54321)
    with patch("api.socket.socket", return_value=fake_socket):
        assert api.get_local_ip() == "192.168.1.5"


def test_local_ip_no_network():
    """TC-10: no network at all -> None, not a crash."""
    with patch("api.socket.socket", side_effect=OSError("Network is unreachable")):
        assert api.get_local_ip() is None
