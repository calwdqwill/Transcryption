#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Auto-update Map of Content in Obsidian Vault."""
import os
from datetime import datetime

VAULT = r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\03-obsidian-vault"
NAMES = {
    "01-Strategy-MOEX": "Arbitrage MOEX",
    "02-Strategy-Crypto": "Crypto Arbitrage",
    "03-Strategy-Scalping": "Scalping",
    "04-Risk-Management": "Risk Management",
    "05-Screeners-Tools": "Screeners and Tools",
    "00-Inbox": "Inbox",
}


def main():
    folders = {}
    for d in sorted(os.listdir(VAULT)):
        p = os.path.join(VAULT, d)
        if not os.path.isdir(p) or d.startswith(".") or d in ("99-Meta", "Trading KB"):
            continue
        files = sorted([os.path.splitext(f)[0] for f in os.listdir(p) if f.endswith(".md")])
        if files:
            folders[d] = files

    lines = [
        "# Trading Knowledge Base - Map of Content",
        "",
        "Auto-updated: " + datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Total notes: " + str(sum(len(v) for v in folders.values())),
        "",
    ]

    for folder in sorted(folders.keys()):
        title = NAMES.get(folder, folder)
        lines.append("## " + title)
        lines.append("")
        for f in folders[folder]:
            lines.append("- " + f)
        lines.append("")

    moc = os.path.join(VAULT, "99-Meta", "Map of Content.md")
    os.makedirs(os.path.dirname(moc), exist_ok=True)
    with open(moc, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("[+] MOC updated:", moc)


if __name__ == "__main__":
    main()
