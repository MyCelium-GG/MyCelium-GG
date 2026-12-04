#!/usr/bin/env python3
"""Rebuilds the mod table in README.md from the wiki's mods.json.

The wiki's mods.json is updated on every mod release, so a new mod (or a new summary)
shows up here without anyone editing this README. Only the part between the
<!-- mods:start --> and <!-- mods:end --> markers is replaced.
"""
import json
import re
import sys
import urllib.request

SOURCE = "https://wiki.mycelium-gg.org/mods.json"
README = "README.md"
START, END = "<!-- mods:start -->", "<!-- mods:end -->"


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def table(mods):
    rows = ["| Mod | What it does | Side | Get it |", "|---|---|---|---|"]
    for mod in mods:
        name = cell(mod["name"])
        if mod.get("source"):
            name = f"[{name}]({mod['source']})"
        get = f"[CurseForge]({mod['download']})" if mod.get("download") else ""
        rows.append(f"| {name} | {cell(mod.get('summary', ''))} | {cell(mod.get('sideLabel', ''))} | {get} |")
    return "\n".join(rows)


def main():
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "mycelium-profile-readme"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.load(response)
    mods = data.get("mods") or []
    if len(mods) < 5:
        sys.exit(f"mods.json has only {len(mods)} mods, refusing to shrink the README")
    readme = open(README, encoding="utf-8").read()
    if START not in readme or END not in readme:
        sys.exit(f"README.md needs the {START} and {END} markers")
    block = f"{START}\n{table(mods)}\n{END}"
    updated = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, readme, flags=re.S)
    if updated != readme:
        open(README, "w", encoding="utf-8").write(updated)
        print(f"README.md updated: {len(mods)} mods")
    else:
        print("README.md already up to date")


if __name__ == "__main__":
    main()
