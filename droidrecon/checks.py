"""Explicit, limited connectivity checks."""
from __future__ import annotations

import socket
import ssl
import urllib.error
import urllib.request


def check_hostname(hostname: str, timeout: float = 5.0) -> dict:
    """Resolve one user-supplied hostname and attempt one HTTPS HEAD request."""
    host = hostname.strip()
    if not host or "/" in host or ":" in host or any(ch.isspace() for ch in host):
        raise ValueError("Enter a hostname only, such as example.com")

    try:
        addresses = sorted({
            result[4][0] for result in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        })
    except socket.gaierror as exc:
        return {"hostname": host, "dns_ok": False, "https_ok": False,
                "error": str(exc)}

    request = urllib.request.Request(f"https://{host}/", method="HEAD",
                                     headers={"User-Agent": "DroidRecon/0.1"})
    https_ok = False
    status = None
    error = None
    try:
        context = ssl.create_default_context()
        with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
            status = response.status
            https_ok = 200 <= response.status < 500
    except urllib.error.HTTPError as exc:
        # A valid HTTP response, including 403/404/405, confirms HTTPS reachability.
        status = exc.code
        https_ok = True
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        error = str(exc)

    return {
        "hostname": host,
        "dns_ok": True,
        "resolved_addresses": addresses,
        "https_ok": https_ok,
        "http_status": status,
        "error": error,
    }
