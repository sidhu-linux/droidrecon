"""Rootless, best-effort Android and network inventory collectors."""
from __future__ import annotations

import os
import platform
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def _run_command(args: list[str], timeout: int = 5) -> str | None:
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout, check=False
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None


def collect_device_info() -> dict:
    """Collect basic OS/runtime details without requesting elevated access."""
    android_release = _run_command(["getprop", "ro.build.version.release"])
    manufacturer = _run_command(["getprop", "ro.product.manufacturer"])
    model = _run_command(["getprop", "ro.product.model"])
    sdk = _run_command(["getprop", "ro.build.version.sdk"])

    return {
        "platform": platform.platform(),
        "system": platform.system(),
        "machine": platform.machine(),
        "python_version": platform.python_version(),
        "android_release": android_release or "Unavailable",
        "manufacturer": manufacturer or "Unavailable",
        "model": model or "Unavailable",
        "android_sdk": sdk or "Unavailable",
        "termux": bool(os.environ.get("TERMUX_VERSION") or Path("/data/data/com.termux").exists()),
        "collected_at": datetime.now(timezone.utc).isoformat(),
    }


def collect_packages() -> dict:
    """List package identifiers using Android's public package-manager CLI."""
    output = _run_command(["pm", "list", "packages"], timeout=15)
    if output is None:
        return {"available": False, "count": 0, "packages": [],
                "note": "Android package listing is unavailable in this environment."}

    packages = sorted({
        line.removeprefix("package:").strip()
        for line in output.splitlines()
        if line.strip().startswith("package:")
    })
    return {"available": True, "count": len(packages), "packages": packages}


def collect_network_info() -> dict:
    """Collect local interface addresses and resolver entries."""
    interfaces: dict[str, list[str]] = {}
    try:
        # getaddrinfo is a portable, unprivileged way to discover addresses
        # associated with the current hostname; it may not expose every interface.
        hostname = socket.gethostname()
        for item in socket.getaddrinfo(hostname, None):
            address = item[4][0].split("%", 1)[0]
            if address not in interfaces.setdefault(hostname, []):
                interfaces[hostname].append(address)
    except OSError:
        pass

    resolvers: list[str] = []
    resolv_conf = Path("/etc/resolv.conf")
    try:
        for line in resolv_conf.read_text(errors="replace").splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0] == "nameserver":
                resolvers.append(parts[1])
    except OSError:
        pass

    return {
        "hostname": socket.gethostname(),
        "addresses": interfaces,
        "dns_resolvers": resolvers,
        "note": "Android may hide interface details from unprivileged applications."
    }
