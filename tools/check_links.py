#!/usr/bin/env python3
"""Check local links in Markdown files.

Usage: check_links.py BASE_DIR < NUL-separated list of .md paths relative to BASE_DIR

Handles inline links with optional titles and <angle brackets>, reference links with
definitions, fenced code blocks and inline code spans (links inside code are ignored).
Not checked: external URLs, #anchors inside files, nested parentheses deeper than one
level in a link destination. Indented code blocks are not recognized, so links inside
them are checked like any other link.
Prints one line per problem. Exit codes: 0 all links fine, 3 broken links found. Any other
code (1 for an unhandled exception such as a SyntaxError, 2 for bad usage) means the
checker itself failed, so callers must not treat it as "links are fine".
"""
import os
import re
import sys
from urllib.parse import unquote

FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})")
FENCE_CLOSE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*$")
CODE_SPAN = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
INLINE = re.compile(
    r"!?\[(?:[^\]\\\n]|\\.)*\]\(\s*"
    r"(<[^>\n]*>|[^()\s]*(?:\([^()\s]*\)[^()\s]*)*)"
    r"(?:\s+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?\s*\)"
)
REFERENCE = re.compile(r"!?\[((?:[^\]\\\n]|\\.)+)\]\[([^\]\n]*)\]")
DEFINITION = re.compile(r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(<[^>\n]*>|\S+)", re.MULTILINE)
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]*:")
EXIT_BROKEN_LINKS = 3


def blank(text):
    """Replace every character except newlines with a space, keeping offsets valid."""
    return re.sub(r"[^\n]", " ", text)


def mask_code(text):
    lines = text.split("\n")
    out = []
    fence = None
    for line in lines:
        if fence is None:
            match = FENCE_OPEN.match(line)
            if match:
                fence = (match.group(1)[0], len(match.group(1)))
                out.append(blank(line))
            else:
                out.append(line)
        else:
            match = FENCE_CLOSE.match(line)
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= fence[1]:
                fence = None
            out.append(blank(line))
    masked = "\n".join(out)
    return CODE_SPAN.sub(lambda m: blank(m.group(0)), masked)


def normalize_label(label):
    return " ".join(label.split()).lower()


def clean_destination(dest):
    dest = dest.strip()
    if dest.startswith("<") and dest.endswith(">"):
        dest = dest[1:-1]
    return dest


def target_exists(base, md_file, dest):
    dest = clean_destination(dest)
    if not dest or dest.startswith("#") or dest.startswith("//") or SCHEME.match(dest):
        return True
    path = unquote(dest.split("#", 1)[0].split("?", 1)[0])
    if not path:
        return True
    if path.startswith("/"):
        full = os.path.join(base, path.lstrip("/"))
    else:
        full = os.path.join(base, os.path.dirname(md_file), path)
    return os.path.exists(os.path.normpath(full))


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def check_file(base, md_file):
    with open(os.path.join(base, md_file), encoding="utf-8", errors="replace") as handle:
        text = mask_code(handle.read())
    problems = []

    definitions = {}
    for match in DEFINITION.finditer(text):
        label = normalize_label(match.group(1))
        definitions.setdefault(label, clean_destination(match.group(2)))
        if not target_exists(base, md_file, match.group(2)):
            problems.append(
                "%s:%d: broken link definition [%s] -> %s"
                % (md_file, line_of(text, match.start()), match.group(1), clean_destination(match.group(2)))
            )

    for match in INLINE.finditer(text):
        if not target_exists(base, md_file, match.group(1)):
            problems.append(
                "%s:%d: broken link -> %s"
                % (md_file, line_of(text, match.start()), clean_destination(match.group(1)))
            )

    for match in REFERENCE.finditer(text):
        label = normalize_label(match.group(2) or match.group(1))
        if label.startswith("^"):
            continue
        if label not in definitions:
            problems.append(
                "%s:%d: undefined link reference [%s]"
                % (md_file, line_of(text, match.start()), match.group(2) or match.group(1))
            )
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    base = sys.argv[1]
    names = [n for n in sys.stdin.buffer.read().decode("utf-8", "replace").split("\0") if n]
    problems = []
    for name in names:
        problems.extend(check_file(base, name))
    for problem in problems:
        print(problem)
    return EXIT_BROKEN_LINKS if problems else 0


if __name__ == "__main__":
    sys.exit(main())
