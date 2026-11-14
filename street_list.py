#!/usr/bin/env python3
"""Write the "All streets by zone" list into index.html from map.html.

    python3 street_list.py

Run after copying a rebuilt map to map.html. Replaces everything between the
<!-- streets:start --> and <!-- streets:end --> markers in index.html.
"""
import html, pathlib, re
from collections import defaultdict

ROOT = pathlib.Path(__file__).parent
START, END = "<!-- streets:start -->", "<!-- streets:end -->"

# Streets split by house number get the range after their name.
SPLIT_NOTE = re.compile(r"^(Nos\.|Odd)")

paths = re.findall(
    r'<path id="[^"]*" class="street[^"]*" data-street="([^"]*)" data-day="([^"]*)"'
    r'(?: data-notes="([^"]*)")?',
    (ROOT / "map.html").read_text())

groups = defaultdict(set)
for street, day, notes in paths:
    name = html.unescape(street).rstrip(".")
    notes = html.unescape(notes or "")
    if SPLIT_NOTE.match(notes):
        name += f" ({notes[0].lower() + notes[1:]})"
    groups[day].add(name)

def items(day):
    return "\n".join(f"        <li>{html.escape(n)}</li>" for n in sorted(groups[day]))

def sentence(day):
    return ", ".join(html.escape(n) for n in sorted(groups[day]))

block = f"""{START}
  <details class="streets">
    <summary>All streets by zone</summary>
    <div class="street-zone" style="--zone: var(--zone-1);">
      <h3>Zone 1</h3>
      <ul>
{items("Mon/Thurs")}
      </ul>
    </div>
    <div class="street-zone" style="--zone: var(--zone-2);">
      <h3>Zone 2</h3>
      <ul>
{items("Tues/Fri")}
      </ul>
    </div>
    <h3>No Village pickup</h3>
    <p>In the Town of Ossining: {sentence("town_only")}.</p>
    <p>Private roads: {sentence("no_pickup")}.</p>
  </details>
  {END}"""

index = ROOT / "index.html"
page = index.read_text()
if START not in page:
    raise SystemExit(f"index.html has no {START} marker")
page = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, page, flags=re.S)
index.write_text(page)
print({day: len(names) for day, names in groups.items()})
