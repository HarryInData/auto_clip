"""Validate PEAKCUT_TEST_PORT parsing without starting the application server."""
import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNNER = ROOT / "tests" / "run.py"

# Import with a known-good environment so module initialization is deterministic.
os.environ["PEAKCUT_TEST_PORT"] = "8799"
spec = importlib.util.spec_from_file_location("peakcut_test_runner", RUNNER)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

fails = []

def check(name, condition):
    print(("PASS " if condition else "FAIL ") + name)
    if not condition:
        fails.append(name)

os.environ["PEAKCUT_TEST_PORT"] = "12345"
check("accepts an explicit valid port", runner._test_port() == 12345)

for boundary in (1, 65535):
    os.environ["PEAKCUT_TEST_PORT"] = str(boundary)
    check(f"accepts boundary port {boundary}", runner._test_port() == boundary)

for invalid in ("", " ", "0", "65536", "not-a-number"):
    os.environ["PEAKCUT_TEST_PORT"] = invalid
    try:
        runner._test_port()
        rejected = False
    except SystemExit as exc:
        rejected = "PEAKCUT_TEST_PORT" in str(exc) and "1 to 65535" in str(exc)
    check(f"rejects invalid port {invalid!r} with a clear message", rejected)

os.environ.pop("PEAKCUT_TEST_PORT", None)
automatic = runner._test_port()
check("chooses an available TCP port when unset", 1 <= automatic <= 65535)

print("ALL PASSED" if not fails else f"{len(fails)} failed")
raise SystemExit(1 if fails else 0)
