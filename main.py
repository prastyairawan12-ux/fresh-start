#!/usr/bin/env python3
"""fresh-start: write the chosen one-liner to /output/entry.txt.

Guards (revision pass):
- exact character count (93) and byte count (95, UTF-8 with em dash)
- pinned sha256 of the exact bytes, verified after writing
- rejects any newline/carriage-return and any leading/trailing whitespace
  in the source text, so the gate can never see a wrapped or padded line
- writes directly (no tempfile-then-rename) with explicit UTF-8
- output mode forced to 0644 and checked with stat() before exit
- exits non-zero if anything does not match exactly
"""

import hashlib
import os
import stat
import sys

TEXT = "Start before you feel ready \u2014 the first messy step teaches more than a hundred perfect plans."

EXPECTED_LENGTH = 93
EXPECTED_BYTES = 95
EXPECTED_SHA256 = "fccbfbbde0b25e66ba74de3c19c02fe47bafe2407f32f5ac74796c07e4f09226"

OUTPUT_PATH = "/output/entry.txt"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    # Guards on the source text itself.
    if "\n" in TEXT or "\r" in TEXT:
        fail("text must be a single line (no newline or carriage return)")
    if TEXT != TEXT.strip():
        fail("text must not have leading or trailing whitespace")
    if len(TEXT) != EXPECTED_LENGTH:
        fail(f"char count {len(TEXT)} != expected {EXPECTED_LENGTH}")
    encoded = TEXT.encode("utf-8")
    if len(encoded) != EXPECTED_BYTES:
        fail(f"byte count {len(encoded)} != expected {EXPECTED_BYTES}")
    if hashlib.sha256(encoded).hexdigest() != EXPECTED_SHA256:
        fail("source text sha256 does not match EXPECTED_SHA256")

    # Write directly (no tempfile-then-rename) with explicit UTF-8.
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(TEXT)

    # Mode must be 0644 before exit.
    os.chmod(OUTPUT_PATH, 0o644)

    # Post-write stat mode check: fail loudly if the mode is not exactly
    # 0o644 (e.g. umask or a filesystem quirk silently changed it).
    actual_mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if actual_mode != 0o644:
        fail(f"output mode {oct(actual_mode)} != expected 0o644")
    if os.path.getsize(OUTPUT_PATH) != EXPECTED_BYTES:
        fail(f"output size {os.path.getsize(OUTPUT_PATH)} != "
             f"expected {EXPECTED_BYTES} bytes")

    # Verify-after-write: read back and compare bytes + sha256.
    with open(OUTPUT_PATH, "rb") as f:
        actual = f.read()
    if actual != encoded:
        fail("output bytes do not match the chosen text")
    digest = hashlib.sha256(actual).hexdigest()
    if digest != EXPECTED_SHA256:
        fail(f"sha256 mismatch: {digest} != {EXPECTED_SHA256}")

    print(f"Wrote {OUTPUT_PATH}: {len(TEXT)} chars, "
          f"sha256 {digest}, mode 0644")


if __name__ == "__main__":
    main()
