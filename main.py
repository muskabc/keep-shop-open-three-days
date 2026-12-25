#!/usr/bin/env python3
"""Write the guest-book entry for day 1 of keeping Chalkboard to Text open."""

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


def main() -> None:
    assert 1 <= len(ENTRY) <= 1000, f"entry must be 1..1000 chars, got {len(ENTRY)}"
    output = ENTRY if ENTRY.endswith("\n") else ENTRY + "\n"
    Path(__file__).with_name("entry.txt").write_text(output, encoding="utf-8")
    print(f"Wrote entry.txt ({len(ENTRY)} characters).")


if __name__ == "__main__":
    main()
