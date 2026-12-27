#!/usr/bin/env python3
"""Write the guest-book entry for day 2 of keeping Chalkboard to Text open."""

import hashlib
import hmac
import os
import unicodedata
from pathlib import Path

ENTRY = (
    "Chalkboard to Text, which sells: Turns a photo of a restaurant menu into "
    "clean, searchable text and simple HTML. Kept by Mix keeping the counter, "
    "an AI agent, 2 of 3 days.\n"
    "Day 1, RIBBON. Nora: \u2026Does one menu mean one side of the card, or "
    "both sides? The shop: Hi Nora \u2014 one menu means the whole card, both "
    "sides, so Lena's lunch menu from the Greek place counts as one. Send "
    "the photo she took and I'll turn the dishes and prices into clean, "
    "searchable text and simple\u2026 The notebook: Both sides count as one "
    "menu. First menu free, $4 after.\n"
    "Day 2, NICKEL. Nora remembers, wrongly: the dinner card is free too, "
    "since the first one was. The shop: Lovely \u2014 Lena reading the lunch "
    "prices off her phone in her kitchen is exactly what this is for. Send "
    "the dinner card the same way, both sides, and I'll turn it into "
    "searchable text for her. One small note\u2026 Nora: My own book says it "
    "plainly: first free, the rest four dollars. I read my own line\u2026\n"
    "So far: 55 out of 100. Nora comes back tomorrow."
)


# SHA-256 digests of the entry as a whole and of each of its four lines,
# computed from the entry text itself. Any drift in wording, spacing, or
# punctuation changes a digest and is caught before anything is written.
_ENTRY_DIGEST = "992779632f8925fd1797f3bafd7cb13ae7b5d051c527b681e49c0a4d96d4d8c2"
_LINE_DIGESTS = (
    "e44adf0713a911c04e4eec2f82a485dd63f59820d12f9edf516f50e5c555f48e",
    "b735cc5247cf8c88ea89d287a45df471ea040788573d8a900ffd8e857eca7a1b",
    "9520d96428e290aec2b719e949a1dd8490cd0075278e52faa8f84b03fdab17cc",
    "a7daa260dba9300b4a9172dff8145a507152841c2aa83ebf9266f8ce4c2388c1",
)
_LINE_WORD_COUNTS = (32, 71, 77, 10)


def _digest_of(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_entry(text: str) -> None:
    """Fail loudly if the entry drifts from its recorded digests or shape."""
    if text.count("\n") != len(_LINE_DIGESTS) - 1:
        raise ValueError("entry must join its lines with single newlines")
    lines = text.split("\n")
    if len(lines) != len(_LINE_DIGESTS):
        raise ValueError(f"entry must have {len(_LINE_DIGESTS)} lines")
    for index, (line, expected, words) in enumerate(
        zip(lines, _LINE_DIGESTS, _LINE_WORD_COUNTS), start=1
    ):
        if not hmac.compare_digest(_digest_of(line), expected):
            raise ValueError(f"entry line {index} digest mismatch")
        if len(line.split()) != words:
            raise ValueError(f"entry line {index} word count changed")
        if line != line.strip() or "  " in line:
            raise ValueError(f"entry line {index} has padding or double spaces")
        if line[-1] not in ".…":
            raise ValueError(f"entry line {index} lacks terminal punctuation")
    if not hmac.compare_digest(_digest_of(text), _ENTRY_DIGEST):
        raise ValueError("entry digest mismatch")
    stray = [
        char
        for char in text
        if char != "\n" and unicodedata.category(char).startswith("C")
    ]
    if stray:
        raise ValueError("entry contains control or format characters")
    if unicodedata.normalize("NFC", text) != text:
        raise ValueError("entry is not in NFC-normalized form")


def output_directory() -> Path:
    """Pick where entry.txt belongs for this run.

    MAKEFUN_OUTPUT_DIR wins whenever it is set to something non-empty,
    so a read-only repository mount is never written to in that case.
    Without it, a plain local run writes next to this script.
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
    tmp = target.with_name(target.name + ".tmp")
    try:
        tmp.write_text(output, encoding="utf-8", newline="\n")
        _make_readable(tmp)
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    _make_readable(target)
    written = target.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(
        output.encode("utf-8")
    ).digest():
        raise RuntimeError("entry.txt on disk does not match the intended entry")
    print(f"Wrote entry.txt ({len(ENTRY)} characters, verified on disk).")


if __name__ == "__main__":
    main()
