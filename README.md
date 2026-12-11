# DroidRecon

A rootless Android security-auditing toolkit designed for Termux. DroidRecon collects basic device and network configuration information, inventories Android packages where the Android shell permits it, and produces local JSON and text reports.

> DroidRecon is a defensive inventory and diagnostics tool. It does not exploit devices, bypass Android permissions, collect private app data, or scan networks for exposed services.

## Features

- Android and Python environment information
- Installed package inventory through the permitted `pm list packages` command (when available)
- Network interface and private IP information
- DNS resolver configuration
- Optional DNS and HTTPS connectivity checks for a hostname you explicitly enter
- JSON and TXT report export
- Works without root; some fields may be unavailable depending on Android version and Termux permissions

## Requirements

- Android device
- Termux from a trusted source
- Python 3.10 or newer

## Installation

```bash
pkg update && pkg upgrade
pkg install python
git clone https://github.com/YOUR-USERNAME/droidrecon.git
cd droidrecon
python -m pip install -r requirements.txt
python droidrecon.py
```

If you have not published the repository yet, download/extract the project folder and run it locally.

## Usage

Run the interactive menu:

```bash
python droidrecon.py
```

Create a full local report:

```bash
python droidrecon.py --report
```

Check DNS/HTTPS connectivity for a hostname you choose:

```bash
python droidrecon.py --check example.com
```

The connectivity check performs DNS resolution and one HTTPS request to the exact hostname supplied. It does not enumerate ports or probe other hosts.

## Permissions and limitations

- Root access is not required.
- Android restricts access to some system details. Unavailable fields are reported as such rather than bypassed.
- Package names are listed only if Android's `pm` command is available to the Termux process.
- Interface details depend on Android and Python permissions.
- The report is saved locally in `reports/`. Review it before sharing because it may contain device and network details.

## Project structure

```text
droidrecon/
├── droidrecon.py
├── droidrecon/
│   ├── __init__.py
│   ├── collectors.py
│   ├── checks.py
│   └── reporting.py
├── tests/
│   └── test_reporting.py
├── reports/
│   └── .gitkeep
├── requirements.txt
├── LICENSE
└── README.md
```

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Responsible use

Use DroidRecon only on your own device or with the device owner's permission. Do not publish reports containing personal identifiers, local IP addresses, or other sensitive details without reviewing and redacting them.

## License

MIT
