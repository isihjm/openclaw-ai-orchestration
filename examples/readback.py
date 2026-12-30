"""Offline file experiment. Run with Python 3.9+ and no arguments."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def read_back(path, before, wanted):
    """Check the final state, without trusting the writer's reply."""
    try:
        after = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "UNKNOWN"
    if after == before:
        return "UNCHANGED"
    if after == wanted:
        return "VERIFIED"
    return "UNKNOWN"


def run_case(path, mode):
    before = {"id": "A", "revision": 2, "state": "draft"}
    wanted = dict(before, revision=3, state="approved")
    path.write_text(json.dumps(before), encoding="utf-8")
    writes = 0
    reply = "Done"

    # Simulate a writer. Count update writes only, excluding fixture setup.
    if mode != "skipped":
        path.write_text(json.dumps(wanted), encoding="utf-8")
        writes += 1
    if mode in ("lost", "unavailable"):
        reply = "(none)"
    if mode == "unavailable":
        # Move our own temporary file to simulate an unavailable readback.
        path.rename(path.with_suffix(".offline"))

    # There is intentionally no retry path, even for UNKNOWN.
    return reply, read_back(path, before, wanted), writes


def main():
    cases = [
        ("Normal update", "normal", ("Done", "VERIFIED", 1)),
        ("Write skipped", "skipped", ("Done", "UNCHANGED", 0)),
        ("Reply lost", "lost", ("(none)", "VERIFIED", 1)),
        ("Readback unavailable", "unavailable", ("(none)", "UNKNOWN", 1)),
    ]
    print(f"{'Scenario':<24}{'Reply':<11}{'Readback':<14}Writes")
    print("-" * 55)
    with TemporaryDirectory() as directory:
        for label, mode, expected in cases:
            result = run_case(Path(directory) / (mode + ".json"), mode)
            reply, status, count = result
            print(f"{label:<24}{reply:<11}{status:<14}{count}")
            if result != expected:
                raise RuntimeError(f"{label}: expected {expected}, got {result}")
    print(f"\n{len(cases)}/{len(cases)} checks passed. No update was retried.")


if __name__ == "__main__":
    main()
