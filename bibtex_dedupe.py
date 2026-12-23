#!/usr/bin/env python3
"""Deduplicate a BibTeX file by citation key, DOI, or normalized title.

Reference managers happily export the same paper three times under
different keys. This keeps the first copy, drops later duplicates, and
prints a report of what was removed and why. Standard library only.
"""
import argparse, re, sys

def parse_entries(text):
    """Split BibTeX text into (entry_type, key, body, raw) tuples."""
    entries, i = [], 0
    while True:
        m = re.search(r"@(\w+)\s*\{", text[i:])
        if not m:
            break
        start = i + m.start()
        depth, j = 0, i + m.end() - 1
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        raw = text[start:j + 1]
        inner = text[i + m.end():j]
        key, _, body = inner.partition(",")
        entries.append((m.group(1).lower(), key.strip(), body, raw))
        i = j + 1
    return entries

def field(body, name):
    m = re.search(r"(?i)\b" + name + r"\s*=\s*[\{\"](.*?)[\}\"]\s*(?:,|$)", body, re.S)
    return m.group(1).strip() if m else ""

def normalize_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower().replace("{", "").replace("}", "")).strip()

def dedupe(entries):
    seen_key, seen_doi, seen_title = {}, {}, {}
    kept, removed = [], []
    for etype, key, body, raw in entries:
        doi = field(body, "doi").lower().removeprefix("https://doi.org/")
        title = normalize_title(field(body, "title"))
        reason = None
        if key.lower() in seen_key:
            reason = f"duplicate key of {seen_key[key.lower()]}"
        elif doi and doi in seen_doi:
            reason = f"same DOI as {seen_doi[doi]}"
        elif title and title in seen_title:
            reason = f"same title as {seen_title[title]}"
        if reason:
            removed.append((key, reason))
        else:
            kept.append((etype, key, body, raw))
            seen_key[key.lower()] = key
            if doi: seen_doi[doi] = key
            if title: seen_title[title] = key
    return kept, removed

def main(argv=None):
    p = argparse.ArgumentParser(description="Remove duplicate BibTeX entries.")
    p.add_argument("file", help=".bib file (or - for stdin)")
    p.add_argument("-o", "--output", help="write cleaned BibTeX here (default: stdout)")
    p.add_argument("--check", action="store_true", help="only report; exit 1 if duplicates exist")
    a = p.parse_args(argv)
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    kept, removed = dedupe(parse_entries(text))
    for key, reason in removed:
        print(f"removed {key}: {reason}", file=sys.stderr)
    print(f"{len(kept)} kept, {len(removed)} removed", file=sys.stderr)
    if a.check:
        return 1 if removed else 0
    out = "\n\n".join(raw for _, _, _, raw in kept) + ("\n" if kept else "")
    if a.output:
        open(a.output, "w", encoding="utf-8").write(out)
    else:
        sys.stdout.write(out)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
