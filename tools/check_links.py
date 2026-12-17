#!/usr/bin/env python3
"""Check that every relative Markdown link in the package points at a file that exists.

External links (http, https, mailto) are not fetched: the check runs offline.
Usage: python3 tools/check_links.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def slugify(text):
    # GitHub-style: lowercase, drop punctuation except '-' and spaces, spaces to '-'
    text = text.strip().lower()
    # remove inline code backticks
    text = text.replace("`", "")
    out = []
    for ch in text:
        if ch.isalnum() or ch in ("-", " "):
            out.append(ch)
        # punctuation (including () . : / ' ,) dropped
    slug = "".join(out).strip()
    slug = re.sub(r"\s+", "-", slug)
    return slug


def heading_slugs(text):
    slugs = []
    seen = {}
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if not m:
            continue
        s = slugify(m.group(2))
        if s == "":
            continue
        n = seen.get(s, 0)
        if n == 0:
            slugs.append(s)
        else:
            slugs.append(f"{s}-{n}")
        seen[s] = n + 1
    return set(slugs)


def main():
    bad, count = [], 0
    slug_cache = {}
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        text_no_code = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code blocks
        for target in LINK_RE.findall(text_no_code):
            if re.match(r"^(https?:|mailto:)", target):
                continue
            if target.startswith("#"):
                count += 1
                frag = target[1:]
                slugs = slug_cache.get(md)
                if slugs is None:
                    slugs = heading_slugs(text_no_code)
                    slug_cache[md] = slugs
                if frag not in slugs:
                    bad.append(f"{md.relative_to(ROOT).as_posix()}: broken anchor {target}")
                continue
            count += 1
            path_part, frag = (target.split("#", 1) + [""])[:2]
            path = (md.parent / path_part).resolve()
            if not path.exists():
                bad.append(f"{md.relative_to(ROOT).as_posix()}: broken link {target}")
                continue
            if frag and path.suffix.lower() == ".md":
                slugs = slug_cache.get(path)
                if slugs is None:
                    try:
                        t = path.read_text(encoding="utf-8")
                    except Exception:
                        t = ""
                    t = re.sub(r"```.*?```", "", t, flags=re.S)
                    slugs = heading_slugs(t)
                    slug_cache[path] = slugs
                if frag not in slugs:
                    bad.append(f"{md.relative_to(ROOT).as_posix()}: broken anchor {target}")
    for b in bad:
        print(f"FAIL {b}")
    print(f"{count} relative links checked, {len(bad)} broken")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
