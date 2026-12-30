"""Validate the test runner's configurable TCP port without starting the server."""
import importlib.util
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("peakcut_test_runner", ROOT / "tests" / "run.py")
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)

fails = []


def check(name, actual, expected):
    ok = actual == expected
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"   got {actual!r}"))
    if not ok:
        fails.append(name)


for value, expected in (("1", 1), ("8799", 8799), ("65535", 65535)):
    check(f"accepts port {value}", runner._parse_test_port(value), expected)

for value in ("", " ", "abc", "0", "-1", "65536"):
    try:
        runner._parse_test_port(value)
        result = "accepted"
    except SystemExit as exc:
        result = str(exc)
    check(f"rejects invalid port {value!r}", result, "PEAKCUT_TEST_PORT must be an integer between 1 and 65535.")

print("ALL PASSED" if not fails else f"{len(fails)} failed")
sys.exit(1 if fails else 0)
