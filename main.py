#!/usr/bin/env python3
"""Copy the bundled entry.txt to the make.fun output directory.

Stdlib only. Reads MAKEFUN_OUTPUT_DIR (default "/output") and writes
entry.txt there, mode 0644, byte-identical to the bundled file.

Fail-fast guard: the bundled entry must satisfy the RULES.txt gate
(UTF-8 text, 1-240 characters, not only whitespace) and the judge's
format (exactly one exact close price, one sentence of reasoning).
Any violation aborts with SystemExit before anything is written.
"""

import os
import re
import shutil
import stat
import sys
from pathlib import Path

# The exact close price this entry calls, stated to the dollar.
EXPECTED_PRICE = "$43,841"

# Hedging words the judge penalises; the entry must contain none of them.
HEDGE_WORDS = ("roughly", "around", "approximately", "about", "~")


def fail(message: str) -> "SystemExit":
    raise SystemExit(f"entry gate failed: {message}")


def validate(text: str) -> None:
    """Enforce the RULES.txt gate plus the judge's format requirements."""
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        fail("entry is not valid UTF-8 text")
    if not (1 <= len(text) <= 240):
        fail(f"entry is {len(text)} characters, gate requires 1-240")
    if not text.strip():
        fail("entry is only white space")
    if text.count(EXPECTED_PRICE) != 1:
        fail(f"entry must state the close price {EXPECTED_PRICE} exactly once")
    # Exactly two sentences: the price call, then one sentence of reasoning.
    sentences = [s for s in re.split(r"\.\s+", text.strip().rstrip(".")) if s.strip()]
    if len(sentences) != 2:
        fail(f"entry must hold exactly two sentences, found {len(sentences)}")
    lowered = text.lower()
    for word in HEDGE_WORDS:
        if word in lowered:
            fail(f"entry contains hedging word {word!r}")
    # The reasoning sentence must name at least one checkable key level.
    if not any(level in text for level in ("$40,832", "$42,000", "$43,800")):
        fail("reasoning names no checkable key level")
    if "?" in text or "!" in text:
        fail("entry must be plain statements, no questions or exclamations")


def main() -> int:
    here = Path(__file__).resolve().parent
    src = here / "entry.txt"
    text = src.read_text(encoding="utf-8")
    validate(text)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / "entry.txt"
    shutil.copyfile(src, dst)
    os.chmod(dst, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    return 0


if __name__ == "__main__":
    sys.exit(main())
