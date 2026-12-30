"""Detect incomplete input in a synthetic startup file. Python 3.9+, offline."""
from hashlib import sha256


def inspect_input(expected, received):
    """Compare exact UTF-8 bytes at the handoff, before a model would run."""
    if received is None:
        return "MISSING"
    if sha256(expected).digest() == sha256(received).digest():
        return "INTACT"
    if len(received) < len(expected) and expected.startswith(received):
        return "TRUNCATED"
    return "CHANGED"


def main():
    original = "Summarize the notes.\nDo not send the draft.\n".encode()
    # A loader may set its flag just because a read returned some bytes.
    cases = [
        ("Full input", original, "INTACT"),
        ("Last rule lost", original.splitlines(keepends=True)[0], "TRUNCATED"),
        ("Same length edit", original.replace(b"not", b"now"), "CHANGED"),
        ("No file", None, "MISSING"),
    ]
    for label, received, expected in cases:
        result = inspect_input(original, received)
        print(f"{label:18} loaded={bool(received)!s:5}  {result}")
        if result != expected:
            raise RuntimeError(f"Expected {expected}, got {result}")
    print(f"{len(cases)}/{len(cases)} checks passed.")


if __name__ == "__main__":
    main()
