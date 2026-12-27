# Config Checker: finds dangerous changes in router and switch settings.
# It compares each device's current settings with an approved copy.

import os
from pathlib import Path

os.system("")   # turns on colors in the Windows terminal
RED, GREEN, RESET = "\033[91m", "\033[92m", "\033[0m"

# If a changed line starts with one of these, it is dangerous.
DANGEROUS = {
    "username":         "User account",
    "access-list":      "Access list",
    "access-class":     "SSH access rule",
    "interface Tunnel": "Tunnel",
    "ip route":         "Static route",
    "logging":          "Logging",
    "monitor session":  "Port mirroring",
}


def read_lines(file):
    """Read a settings file, skipping blank lines and '!' lines."""
    lines = [line.strip() for line in file.read_text().splitlines()]
    return {line for line in lines if line and not line.startswith("!")}


def show_change(action, line):
    """Print one change. Return 1 if it is dangerous, otherwise 0."""
    line = line.split(" secret ")[0].split(" password ")[0]   # hide passwords
    for start, name in DANGEROUS.items():
        if line.startswith(start):
            print(f"{RED}  ALERT: {name} {action}: {line}{RESET}")
            return 1
    print(f"  Other change, {action}: {line}")
    return 0


folder = Path(__file__).resolve().parent
alerts = 0

for approved_file in sorted((folder / "approved").glob("*.txt")):
    print(f"\n{approved_file.stem}")
    current_file = folder / "current" / approved_file.name
    if not current_file.exists():
        print(f"{RED}  NOT CHECKED: no current settings file{RESET}")
        continue

    approved = read_lines(approved_file)
    current = read_lines(current_file)
    added = current - approved      # lines that are new
    removed = approved - current    # lines that disappeared

    for line in sorted(added):
        alerts += show_change("ADDED", line)
    for line in sorted(removed):
        alerts += show_change("REMOVED", line)
    if not added and not removed:
        print(f"{GREEN}  OK: no changes{RESET}")

print(f"\nTotal alerts: {alerts}")
