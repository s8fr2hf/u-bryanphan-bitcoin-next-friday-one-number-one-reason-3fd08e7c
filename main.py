#!/usr/bin/env python3
"""Write the one-line Bitcoin call for next Friday to entry.txt.

The gate for this bounty is deliberately tiny: one exact USD price for
Friday 2026-12-18 plus one concrete reason, in at most 160 characters.
This program owns that line, sanity-checks it before anything touches
disk, and drops it into the output directory the runner points at.
"""

import os
import sys
import tempfile

# The call itself. One number, one reason, no range and no hedge:
# the $46,649 washout low says the panic leg is finished, while the
# Dec 10 breakdown from the $50,432 open leaves trapped buyers overhead
# who will sell into strength, so the bounce stalls below $50k.
LINE = (
    "Bitcoin closes next Friday at $49,240: the extreme-fear washout "
    "to $46,649 is done, but the Dec 10 breakdown from $50,432 caps "
    "this bounce under $50k."
)

MAX_CHARS = 160


def validate(text):
    """Reject anything the one-line gate would reject, loudly."""
    if not text:
        raise ValueError("entry line is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(
            "entry line is %d chars, limit is %d" % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry line must be a single line")
    for ch in text:
        code = ord(ch)
        if code < 0x20 or code == 0x7F:
            raise ValueError("entry line contains a control character")
    # The brief asks for one dated call, not a floating opinion: the
    # line must name the day it prices and carry a dollar figure, so a
    # future edit that drops either fails here instead of at the gate.
    if "next Friday" not in text:
        raise ValueError("entry line must name next Friday")
    if "$" not in text:
        raise ValueError("entry line must carry a dollar price")
    return text


def output_dir():
    """Where entry.txt belongs: runner-provided dir, else /output."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return chosen if chosen else "/output"


def write_entry(text, directory):
    """Write entry.txt atomically with mode 0644.

    The text lands in a temp file in the same directory first, then a
    rename swaps it into place, so a reader never sees a half-written
    line. Only the file gets chmodded; directories are left alone.
    """
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text + "\n")
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, os.path.join(directory, "entry.txt"))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main(argv):
    line = validate(LINE)
    if "--check" in argv[1:]:
        print(line)
        print("%d chars" % len(line))
        return 0
    write_entry(line, output_dir())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
