"""Check the tracked working tree for unresolved Git merge markers before deployment."""
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MARKER = re.compile(rb"^(?:<{7}|>{7}|={7}|\|{7})(?:\s|$)")

def main():
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    failures = []
    for name in paths.split(b"\0"):
        if not name:
            continue
        path = ROOT / name.decode("utf-8")
        data = path.read_bytes()
        if b"\0" in data:
            continue
        for number, line in enumerate(data.splitlines(), 1):
            if MARKER.match(line):
                failures.append(f"{path.relative_to(ROOT)}:{number}")
    if failures:
        print("Unresolved Git conflict markers:", *failures, sep="\n", file=sys.stderr)
        return 1
    print("Tracked source passed the conflict-marker check.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
