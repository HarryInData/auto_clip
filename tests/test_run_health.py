"""Test health-endpoint polling and response cleanup without starting PeakCut."""
import importlib.util
from pathlib import Path
import sys
from unittest.mock import patch
from urllib.error import URLError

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


class FakeResponse:
    def __init__(self, status):
        self.status = status
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.closed = True


ok_response = FakeResponse(200)
with patch.object(runner.urllib.request, "urlopen", return_value=ok_response):
    check("accepts a successful health response", runner._server_ready("http://localhost/healthz"), True)
check("closes a successful health response", ok_response.closed, True)

error_response = FakeResponse(503)
with patch.object(runner.urllib.request, "urlopen", return_value=error_response):
    check("rejects a non-200 health response", runner._server_ready("http://localhost/healthz"), False)
check("closes a non-200 health response", error_response.closed, True)

with patch.object(runner.urllib.request, "urlopen", side_effect=URLError("not ready")):
    check("treats a connection failure as not ready", runner._server_ready("http://localhost/healthz"), False)

print("ALL PASSED" if not fails else f"{len(fails)} failed")
sys.exit(1 if fails else 0)
