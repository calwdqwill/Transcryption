#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Авто-тегирование заметок на основе ключевых слов.
Обновляет frontmatter в .md файлах.
"""
import os
import sys
import re
import argparse
from pathlib import Path
import yaml

# Fix Windows console encoding for Russian output
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Правила: тег -> список ключевых слов
KEYWORD_RULES = {
    "MOEX": ["моекс", "биржа", "фортс", "спб", "российский рынок", "рубль", "сбер", "газпром", "импл", "фьючерс", "фортс"],
    "Crypto": ["крипто", "bitcoin", "btc", "eth", "binance", "bybit", "биржа крипта", "defi", "блокчейн", "токен", "мемкоин"],
    "Scalping": ["скальп", "скальпер", "м1", "м5", "таймфрейм", "объем", "стакан", "лампа", "бокс"],
    "Arbitrage": ["арбитраж", "спред", "базис", "кривой", "троич", "паритет", "перекос"],
    "Risk": ["риск", "stop loss", "стоп", "просадка", "маржа", "плечо", "ликвидация", "манименеджмент"],
    "Screeners": ["скринер", "сканер", " фильтр", "alert", "сигнал"],
}


def detect_topics(text: str) -> list:
    text_lower = text.lower()
    topics = []
    for topic, keywords in KEYWORD_RULES.items():
        if any(kw in text_lower for kw in keywords):
            topics.append(topic)
    return topics if topics else ["Unsorted"]


def process_file(md_path: Path):
    content = md_path.read_text(encoding="utf-8")

    # Разделяем frontmatter и тело
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            frontmatter = yaml.safe_load(parts[1])
            body = parts[2]
        else:
            frontmatter = {}
            body = content
    else:
        frontmatter = {}
        body = content

    if frontmatter.get("status") in ("processed", "enriched", "tagged"):
        return

    topics = detect_topics(body)
    frontmatter["topic"] = topics

    # Генерируем теги из текста (топ-10 частых значимых слов)
    words = re.findall(r'[а-яА-Яa-zA-Z]{4,}', body.lower())
    # Простая эвристика: убираем стоп-слова, берем частые
    stop_words = set(["этот", "который", "такой", "очень", "также", "когда", "где", "есть", "будет", "можно", "нужно", "чтобы", "потому", "если", "все", "только", "как", "что", "для", "при", "про", "над", "под", "от", "до", "из", "за", "об"])
    filtered = [w for w in words if w not in stop_words and len(w) > 4]
    from collections import Counter
    top_words = [w for w, c in Counter(filtered).most_common(8)]
    frontmatter["tags"] = top_words
    frontmatter["status"] = "tagged"

    new_content = f"---\n{yaml.dump(frontmatter, allow_unicode=True, sort_keys=False)}---{body}"
    md_path.write_text(new_content, encoding="utf-8")
    print(f"[TAGGED] {md_path.name} -> topics: {topics}")


def main():
    parser = argparse.ArgumentParser(description="Авто-тегирование заметок")
    parser.add_argument("--input", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw",
                        help="Папка с .md файлами (включая подпапки)")
    args = parser.parse_args()

    md_files = list(Path(args.input).rglob("*.md"))
    if not md_files:
        print("[!] .md файлы не найдены")
        return

    for md in md_files:
        try:
            process_file(md)
        except Exception as e:
            print(f"[!] Ошибка в {md.name}: {e}")

    print(f"[+] Обработано файлов: {len(md_files)}")


if __name__ == "__main__":
    main()
