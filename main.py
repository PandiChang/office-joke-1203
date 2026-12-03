#!/usr/bin/env python3
"""Publish the one-line office joke to /output/entry.txt.

The make.fun gate for this bounty accepts a single line of UTF-8 text,
1 to 200 characters, not only whitespace. This program reads the joke
from the entry.txt beside it, checks it against that gate, writes it to
/output/entry.txt and reads the file back to confirm the bytes on disk
are exactly the joke that was checked.
"""

import sys
from pathlib import Path

MAX_CHARS = 200
SOURCE = Path(__file__).with_name("entry.txt")
OUTPUT = Path("/output/entry.txt")
FALLBACK = Path(__file__).with_name("output") / "entry.txt"


def load_joke() -> str:
    """Return the joke, requiring the file to hold exactly the joke.

    The file may end with one trailing newline and nothing else: no
    leading blank lines, no padding, no extra lines. A looser read that
    strips whitespace would silently pass a file whose bytes differ
    from the text that was checked, so the shape is enforced here.
    """
    raw = SOURCE.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(f"entry.txt is not valid UTF-8: {exc}") from exc
    if text.endswith("\n"):
        text = text[:-1]
    if text != text.strip() or "\n" in text or "\r" in text:
        raise ValueError(
            "entry.txt must hold exactly the one-line joke "
            "(one optional trailing newline, nothing else)"
        )
    return text


def check(joke: str) -> None:
    problems = []
    if not joke.strip():
        problems.append("entry is empty or whitespace only")
    if len(joke) > MAX_CHARS:
        problems.append(
            f"entry is {len(joke)} characters, over the {MAX_CHARS} limit"
        )
    if problems:
        raise ValueError("; ".join(problems))


def publish(joke: str) -> Path:
    data = joke.encode("utf-8")
    for target in (OUTPUT, FALLBACK):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            return target
        except OSError:
            continue
    raise OSError("no writable output path")


def main() -> int:
    try:
        joke = load_joke()
        check(joke)
        written = publish(joke)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if written.read_bytes() != joke.encode("utf-8"):
        print("error: readback does not match the checked entry", file=sys.stderr)
        return 1
    print(joke)
    print(
        f"({len(joke)} characters, {len(joke.encode('utf-8'))} bytes, "
        f"written to {written})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
