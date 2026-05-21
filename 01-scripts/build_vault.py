#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Сборка Obsidian Vault из обработанных .md файлов.
Раскидывает файлы по папкам на основе topic в frontmatter.
"""
import os
import sys
import shutil
import argparse
from pathlib import Path
import yaml

# Fix Windows console encoding for Russian output
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Маппинг topic -> папка vault
TOPIC_FOLDERS = {
    "MOEX": "01-Strategy-MOEX",
    "Crypto": "02-Strategy-Crypto",
    "Scalping": "03-Strategy-Scalping",
    "Risk": "04-Risk-Management",
    "Screeners": "05-Screeners-Tools",
    "Arbitrage": None,  # Распределяется по под-темам или в обе
}

DEFAULT_FOLDER = "00-Inbox"


def parse_frontmatter(md_path: Path) -> dict:
    content = md_path.read_text(encoding="utf-8")
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return yaml.safe_load(parts[1]) or {}
    return {}


def choose_folder(frontmatter: dict) -> str:
    topics = frontmatter.get("topic", [])
    source = frontmatter.get("source", "")
    
    # Специальное правило: если имя файла явно про крипту — отправляем в Crypto
    if "крипто" in source.lower() or "crypto" in source.lower() or "биткоин" in source.lower() or "bitcoin" in source.lower():
        if "Crypto" in topics:
            return TOPIC_FOLDERS["Crypto"]
    
    # Приоритет: конкретные стратегии > общие
    priority = ["MOEX", "Crypto", "Scalping", "Risk", "Screeners"]
    for p in priority:
        if p in topics:
            return TOPIC_FOLDERS[p]
    return DEFAULT_FOLDER


def build_vault(raw_dir: str, vault_dir: str):
    raw_path = Path(raw_dir)
    vault_path = Path(vault_dir)
    vault_path.mkdir(parents=True, exist_ok=True)

    md_files = list(raw_path.rglob("*.md"))
    print(f"[*] Найдено .md файлов: {len(md_files)}")

    copied = 0
    for md in md_files:
        fm = parse_frontmatter(md)
        folder_name = choose_folder(fm)
        target_dir = vault_path / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)

        target_file = target_dir / md.name

        # Удаляем старые дубли этого файла из других папок vault
        for existing in vault_path.rglob(md.name):
            if existing.resolve() != target_file.resolve():
                print(f"  [CLEAN] Удалён дубль: {existing.relative_to(vault_path)}")
                existing.unlink()

        # Если файл уже есть и новее — пропускаем
        if target_file.exists() and target_file.stat().st_mtime >= md.stat().st_mtime:
            continue

        shutil.copy2(md, target_file)
        copied += 1

    print(f"[+] Скопировано/обновлено файлов: {copied}")
    print(f"[*] Vault готов: {vault_path}")


def main():
    parser = argparse.ArgumentParser(description="Сборка Obsidian Vault")
    parser.add_argument("--raw", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw",
                        help="Папка с обработанными .md")
    parser.add_argument("--vault", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\03-obsidian-vault",
                        help="Путь к Obsidian Vault")
    args = parser.parse_args()

    build_vault(args.raw, args.vault)


if __name__ == "__main__":
    main()
