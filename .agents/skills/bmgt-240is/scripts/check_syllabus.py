#!/usr/bin/env python3
"""Check a syllabus HTML file against course-facts.md.
Usage: python3 check_syllabus.py course-facts.md syllabus.html"""
import html
import re
import sys
from datetime import date, timedelta

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
failed = False


def report(ok, message):
    global failed
    failed = failed or not ok
    print(("PASS  " if ok else "FAIL  ") + message)


def section(text, name):
    m = re.search(rf"^## {re.escape(name)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    facts = open(sys.argv[1], encoding="utf-8").read()
    raw = open(sys.argv[2], encoding="utf-8").read()
    raw = re.sub(r"(?is)<(style|script)\b.*?</\1>|<!--.*?-->", " ", raw)
    raw = re.sub(r"(?i)</?(p|div|li|tr|h\d|table|section|ul|ol|br)\b[^>]*>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    flat = " ".join(text.split()).lower()

    def fact(label):
        m = re.search(rf"^- {re.escape(label)}:[ \t]*(\S.*)$", facts, re.M)
        if not m:
            sys.exit(f"FAIL  '{label}' is missing from the facts file")
        return m.group(1).strip()

    # Weights
    rows = re.findall(r"^\|\s*(.+?)\s*\|\s*([\d.]+)%\s*\|", section(facts, "Grading"), re.M)
    total = sum(float(w) for _, w in rows)
    report(abs(total - 100) < 0.001, f"weights in the facts file total {total:g}%")

    # Sessions
    days = {DAYS.index(d.strip().lower()[:3]) for d in fact("Meeting days").split(",")}
    day, last = (date.fromisoformat(fact(x)) for x in ("First class", "Last class"))
    skip = set(re.findall(r"\d{4}-\d\d-\d\d", fact("No-class dates")))
    count = 0
    while day <= last:
        count += day.weekday() in days and day.isoformat() not in skip
        day += timedelta(1)
    report(count == int(fact("Sessions")),
           f"calendar gives {count} sessions, facts file says {fact('Sessions')}")

    # Facts that must appear, and old text that must not
    for label in ("Term", "Section", "CRN", "Room"):
        value = fact(label)
        report(value.lower() in flat, f"{label} '{value}' appears in the syllabus")
    for old in re.findall(r"^- (.+)$", section(facts, "Text that must not appear"), re.M):
        report(old.strip().lower() not in flat, f"no leftover '{old.strip()}'")

    # Things a person or model has to judge
    for line in text.splitlines():
        line = " ".join(line.split())
        if re.search(r"attendance|attend\b", line, re.I) and re.search(
                r"%|\bpoints?\b|bonus|extra credit|percent", line, re.I):
            print("REVIEW  attendance near a grade word: " + line[:200])
    print("REVIEW  compare the syllabus weights with: "
          + "; ".join(f"{n} {w}%" for n, w in rows))
    print("REVIEW  'TBA' appears", len(re.findall(r"\btba\b", flat)), "time(s)")
    print("\nRESULT:", "FAIL" if failed else "PASS")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
