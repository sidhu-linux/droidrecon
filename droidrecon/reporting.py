"""Report assembly and local export."""
from __future__ import annotations

import json
from pathlib import Path


def build_report(device: dict, packages: dict, network: dict) -> dict:
    return {
        "tool": "DroidRecon",
        "version": "0.1.0",
        "device": device,
        "package_inventory": packages,
        "network": network,
    }


def save_report(report: dict, output_dir: str | Path = "reports") -> tuple[Path, Path]:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = report["device"].get("collected_at", "report").replace(":", "-")
    json_path = directory / f"droidrecon-{stamp}.json"
    txt_path = directory / f"droidrecon-{stamp}.txt"

    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    device = report["device"]
    packages = report["package_inventory"]
    network = report["network"]
    lines = [
        "DROIDRECON SECURITY INVENTORY",
        "=" * 32,
        f"Platform: {device.get('platform', 'Unknown')}",
        f"Android release: {device.get('android_release', 'Unknown')}",
        f"Manufacturer: {device.get('manufacturer', 'Unknown')}",
        f"Model: {device.get('model', 'Unknown')}",
        f"Termux detected: {device.get('termux', False)}",
        "",
        f"Package inventory available: {packages.get('available', False)}",
        f"Package count: {packages.get('count', 0)}",
        "",
        f"Hostname: {network.get('hostname', 'Unknown')}",
        f"DNS resolvers: {', '.join(network.get('dns_resolvers', [])) or 'Unavailable'}",
        "",
        "Review this report before sharing; it may contain device/network details.",
    ]
    txt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return json_path, txt_path
