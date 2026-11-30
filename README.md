# TeamNet – IPv4/IPv6 Address Application

DEVASC Project Activities 3 and 4. Moved here from [godybok/TeamNet-IPv4-IPv6-Repository.](https://github.com/godybok/TeamNet-IPv4-IPv6-Repository.) (Activity 3) with its full history. A Python tool that shows a network technician the computer's local LAN address and its public IPv4 and IPv6 addresses, with location, country code, ISP and ASN for each.

![CI](https://github.com/Cezeoo/TeamNet-IP-App/actions/workflows/ci.yml/badge.svg)

## Team

| Member | Role |
|---|---|
| Gavin Adrian Santos | Lead Python Developer & repository owner (new features, tests, GitHub Actions pipeline, branch protection) |
| Brian Louis Ralleta | Scrum Master |
| Andrei Hernandez | Repository Maintainer (Activity 3 repository); presenter |

## Setup and run

```
pip install -r requirements.txt
python ip_app.py              # show the dashboard
python ip_app.py --csv        # also save the results to ip_log.csv
python ip_app.py --csv my.csv # save to another file
```

## Features

| Feature | Added in | File |
|---|---|---|
| Public IPv4 and IPv6 with location, ISP and ASN | Activity 3 | `api.py`, `display.py` |
| Local LAN IP (e.g. 192.168.1.5) | Activity 4 | `api.py` → `get_local_ip()` |
| Automatic retry when ipapi.co rate-limits or the connection drops (3 tries, waits 2s then 4s) | Activity 4 | `api.py` → `get_ip_details()` |
| Save results to a CSV log | Activity 4 | `export.py`, `--csv` option |

## Files

| File | What it does |
|---|---|
| `api.py` | Gets the data: ipify, ipapi.co and the local address. Never prints. |
| `display.py` | Prints the dashboard. Never calls the internet. |
| `export.py` | Writes results to a CSV file (adds rows, header only once). |
| `ip_app.py` | Main program and the `--csv` option. |
| `tests/` | Automated tests (pytest). |
| `.github/workflows/ci.yml` | The GitHub Actions pipeline. |

## Automated tests

```
pip install -r requirements-dev.txt
pytest -v
```

The tests never use the real internet. They replace the API calls with fake replies ("mocks"), so they give the same result every time and don't use up ipapi.co's daily limit.

- `tests/test_smoke.py`: basics that must always work (TC-00a–c)
- `tests/test_api.py`: public IPs, retry and local IP (TC-01–10)
- `tests/test_display_export.py`: dashboard, CSV export and the whole app (TC-11–18)

## CI/CD pipeline (GitHub Actions)

`.github/workflows/ci.yml` runs automatically:

1. **On every push to any branch and every pull request into main**, job `tests`:
   install Python 3.12 → install requirements → flake8 (syntax errors, undefined names) → `pytest -v`.
2. **Only after a change reaches main and the tests passed**, job `package` uploads the app as a downloadable zip (Actions tab → the run → Artifacts).

`main` is protected (Settings → Branches): a pull request can only be merged when the `tests` check passes.

## How to add a feature

1. Make a branch from main.
2. Change the code and add a test for the new behaviour in `tests/`.
3. Open a pull request. Wait for the green check, get a review, then merge.

## Backlog

- Simple GUI with Tkinter or Flask
- Look up any IP address typed in by the technician
- Show local IPv6 (link-local) address
- Run the tests on more Python versions (matrix build)
