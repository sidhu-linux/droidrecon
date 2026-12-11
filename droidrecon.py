#!/usr/bin/env python3
"""DroidRecon command-line entry point."""
from __future__ import annotations

import argparse
import json

from droidrecon.checks import check_hostname
from droidrecon.collectors import (
    collect_device_info, collect_network_info, collect_packages
)
from droidrecon.reporting import build_report, save_report


def run_inventory() -> dict:
    print("[*] Collecting basic device information...")
    device = collect_device_info()
    print("[*] Reading package inventory where permitted...")
    packages = collect_packages()
    print("[*] Collecting local network configuration...")
    network = collect_network_info()
    return build_report(device, packages, network)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rootless Android device inventory and diagnostics"
    )
    parser.add_argument("--report", action="store_true",
                        help="collect inventory and save JSON/TXT reports")
    parser.add_argument("--check", metavar="HOSTNAME",
                        help="check DNS and HTTPS reachability for one hostname")
    args = parser.parse_args()

    if args.check:
        try:
            result = check_hostname(args.check)
        except ValueError as exc:
            parser.error(str(exc))
        print(json.dumps(result, indent=2))
        return

    report = run_inventory()
    print("\n=== DEVICE SUMMARY ===")
    for key in ("manufacturer", "model", "android_release", "termux"):
        print(f"{key.replace('_', ' ').title()}: {report['device'].get(key)}")
    print(f"Packages listed: {report['package_inventory']['count']}")
    print(f"DNS resolvers found: {len(report['network']['dns_resolvers'])}")

    if args.report:
        json_path, txt_path = save_report(report)
        print(f"\n[+] JSON report: {json_path}")
        print(f"[+] TXT report:  {txt_path}")
    else:
        answer = input("\nSave a local report? [y/N]: ").strip().lower()
        if answer == "y":
            json_path, txt_path = save_report(report)
            print(f"[+] Saved: {json_path} and {txt_path}")


if __name__ == "__main__":
    main()
