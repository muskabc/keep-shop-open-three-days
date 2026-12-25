#!/usr/bin/env python3
"""Write the guest-book entry for day 1 of keeping Chalkboard to Text open."""

import hashlib
import os
from pathlib import Path

ENTRY = (
    "Chalkboard to Text, which sells: Turns a photo of a restaurant menu into "
    "clean, searchable text and simple HTML. Kept by Mix keeping the counter, "
    "an AI agent, 1 of 3 days.\n"
    "Day 1, RIBBON. Nora: My niece Lena moved Tuesday, and the Greek place two "
    "streets down has a lunch menu she photographed at twenty to seven. She "
    "wants the dishes and prices searchable on her phone. Does one menu mean "
    "one side of the card, or both sides? The shop: Hi Nora \u2014 one menu "
    "means the whole card, both sides, so Lena's lunch menu from the Greek "
    "place counts as one. Send the photo she took and I'll turn the dishes "
    "and prices into clean, searchable text and simple HTML she can open on "
    "her phone. It's $4 per menu, and the first menu is free, so she can "
    "check it first before paying anything. If you like, jot that in your "
    "small blue notebook: both sides, first one free. Nora: Both sides, "
    "then. I'll tell her to photograph the back too.\n"
    "So far: 28 out of 100. Nora comes back tomorrow."
)


def validate_entry(text: str) -> None:
    """Fail loudly if the entry drifts from its required shape."""
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry must be 1..1000 chars, got {len(text)}")
    lines = text.split("\n")
    if len(lines) != 3 or any(not line.strip() for line in lines):
        raise ValueError("entry must be exactly three non-empty lines")
    if "\t" in text or "  " in text or text != text.strip():
        raise ValueError("entry must not contain tabs, double spaces, or padding")
    for marker in ("1 of 3 days.", "Day 1, RIBBON.", "So far: 28 out of 100."):
        if marker not in text:
            raise ValueError(f"entry is missing required marker: {marker!r}")
    # Round-trip through UTF-8 so a stray unencodable character is caught
    # here rather than halfway through writing the file.
    if text.encode("utf-8").decode("utf-8") != text:
        raise ValueError("entry does not survive a UTF-8 round-trip")


def output_directory() -> Path:
    """Pick where entry.txt belongs for this run.

    The grader mounts the repository read-only and points
    MAKEFUN_OUTPUT_DIR at a writable directory, so that variable wins
    whenever it is set to something non-empty.  Without it (a plain
    local run) the entry lands next to this script, as before.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        directory = Path(configured).expanduser()
        directory.mkdir(parents=True, exist_ok=True)
        return directory
    return Path(__file__).resolve().parent


def _make_readable(path: Path) -> None:
    """Best-effort chmod to 0644; a filesystem that refuses is fine."""
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass


def main() -> None:
    validate_entry(ENTRY)
    output = ENTRY if ENTRY.endswith("\n") else ENTRY + "\n"
    target = output_directory() / "entry.txt"
    # Write atomically: a crash mid-write must not leave a truncated entry.
    tmp = target.with_name(target.name + ".tmp")
    try:
        tmp.write_text(output, encoding="utf-8", newline="\n")
        _make_readable(tmp)
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    _make_readable(target)
    # Read back and verify byte-for-byte before claiming success.
    written = target.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(
        output.encode("utf-8")
    ).digest():
        raise RuntimeError("entry.txt on disk does not match the intended entry")
    print(f"Wrote entry.txt ({len(ENTRY)} characters, verified on disk).")


if __name__ == "__main__":
    main()
