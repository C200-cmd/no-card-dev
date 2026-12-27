#!/usr/bin/env python3
"""free-tier keeper: check your free hosting / domains / sites before they expire.

Zero dependencies (Python 3.9+ standard library only).

Usage:
    python keeper.py config.json            # human-readable report
    python keeper.py config.json --json     # machine-readable report
    python keeper.py config.json --warn-days 30

Exit code is 1 when anything is down or expires within the warning window,
so it drops straight into cron / GitHub Actions. Invalid configuration exits 2.

Config format (see config.example.json):
    {
      "warn_days": 30,
      "items": [
        {"name": "My site", "url": "https://example.com",
         "expires": "2036-12-13", "note": "free domain, renew before expiry"}
      ]
    }
"""
import argparse
import json
import socket
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone


def days_until(date_str, today=None):
    """Whole days from today until an ISO date (YYYY-MM-DD). None if unset."""
    if not date_str:
        return None
    expiry = date.fromisoformat(date_str)
    return (expiry - (today or date.today())).days


def check_http(url, timeout=15):
    """Return (status_code_or_None, error_or_None)."""
    req = urllib.request.Request(url, headers={"User-Agent": "no-card-dev-keeper/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, None
    except urllib.error.HTTPError as e:
        return e.code, None
    except Exception as e:  # DNS, TLS, timeout, proxy, ...
        return None, f"{type(e).__name__}: {e}"


def check_tls_expiry(hostname, port=443, timeout=10):
    """Return days until the TLS certificate expires, or None if unknown."""
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()
        not_after = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
        return (not_after - datetime.now(timezone.utc)).days
    except Exception:
        return None


def evaluate(item, warn_days, today=None, http_checker=check_http, tls_checker=check_tls_expiry):
    """Evaluate one config item into a report dict."""
    name = item.get("name") or item.get("url") or "(unnamed)"
    url = item.get("url", "")
    problems = []

    status, error = (None, None)
    if url:
        status, error = http_checker(url)
        if error:
            problems.append(f"unreachable ({error})")
        elif status and status >= 400:
            problems.append(f"HTTP {status}")

    expiry_days = days_until(item.get("expires"), today=today)
    if expiry_days is not None:
        if expiry_days < 0:
            problems.append(f"EXPIRED {-expiry_days} days ago")
        elif expiry_days <= warn_days:
            problems.append(f"expires in {expiry_days} days")

    tls_days = None
    endpoint = urllib.parse.urlsplit(url)
    if endpoint.scheme == "https":
        if endpoint.port is None:
            tls_days = tls_checker(endpoint.hostname)
        else:
            tls_days = tls_checker(endpoint.hostname, endpoint.port)
        if tls_days is not None and tls_days <= warn_days:
            problems.append(f"TLS certificate expires in {tls_days} days")

    return {
        "name": name,
        "url": url,
        "http_status": status,
        "expires": item.get("expires"),
        "expiry_days": expiry_days,
        "tls_days": tls_days,
        "note": item.get("note", ""),
        "ok": not problems,
        "problems": problems,
    }


def format_report(results, warn_days):
    lines = [f"Free-tier keeper report — warning window: {warn_days} days", ""]
    for r in results:
        mark = "OK  " if r["ok"] else "WARN"
        detail = []
        if r["http_status"]:
            detail.append(f"HTTP {r['http_status']}")
        if r["expiry_days"] is not None:
            detail.append(f"expires in {r['expiry_days']}d ({r['expires']})")
        if r["tls_days"] is not None:
            detail.append(f"TLS {r['tls_days']}d")
        lines.append(f"[{mark}] {r['name']} — {r['url']}")
        if detail:
            lines.append(f"       {' · '.join(detail)}")
        for p in r["problems"]:
            lines.append(f"       ! {p}")
        if r["note"]:
            lines.append(f"       note: {r['note']}")
    bad = sum(1 for r in results if not r["ok"])
    lines.append("")
    lines.append(f"{len(results) - bad}/{len(results)} healthy" + (f", {bad} need attention" if bad else ""))
    return "\n".join(lines)


def load_config(path, warn_override=None):
    """Read and validate the entire config before performing any checks."""
    with open(path, encoding="utf-8") as f:
        config = json.load(f)
    if not isinstance(config, dict):
        raise ValueError("configuration must be a JSON object")

    warn_days = warn_override if warn_override is not None else config.get("warn_days", 30)
    if type(warn_days) is not int or warn_days < 0:
        raise ValueError("warn_days must be a non-negative integer")

    items = config.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a non-empty list of check targets")

    for index, item in enumerate(items, 1):
        prefix = f"item {index}"
        if not isinstance(item, dict):
            raise ValueError(f"{prefix}: must be an object")
        for field in ("name", "url", "expires", "note"):
            if field in item and not isinstance(item[field], str):
                raise ValueError(f"{prefix}: {field} must be a string")
        url = item.get("url", "")
        expires = item.get("expires", "")
        if not url and not expires:
            raise ValueError(f"{prefix}: provide a URL or an expiry date")
        if url:
            try:
                parsed = urllib.parse.urlsplit(url)
                valid = (parsed.scheme in ("http", "https") and parsed.hostname
                         and parsed.username is None and parsed.password is None
                         and not any(c.isspace() or ord(c) < 32 for c in url))
                # Accessing port validates malformed/out-of-range port numbers.
                valid = valid and parsed.port != 0
            except ValueError:
                valid = False
            if not valid:
                raise ValueError(f"{prefix}: use a valid HTTP(S) URL without credentials")
        if expires:
            try:
                parsed_date = date.fromisoformat(expires)
                if parsed_date.isoformat() != expires:
                    raise ValueError
            except ValueError:
                raise ValueError(f"{prefix}: expires must be a valid YYYY-MM-DD date") from None
    return items, warn_days


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config", help="path to config JSON")
    parser.add_argument("--json", action="store_true", help="output JSON instead of text")
    parser.add_argument("--warn-days", type=int, default=None,
                        help="warn when expiry is within this many days (default: config warn_days or 30)")
    args = parser.parse_args(argv)

    try:
        items, warn_days = load_config(args.config, args.warn_days)
    except (OSError, ValueError) as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2

    results = [evaluate(item, warn_days) for item in items]
    if args.json:
        print(json.dumps({"warn_days": warn_days, "results": results}, ensure_ascii=False, indent=2))
    else:
        print(format_report(results, warn_days))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    # Keep redirected JSON and reports readable across Windows code pages.
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and not stream.isatty():
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
