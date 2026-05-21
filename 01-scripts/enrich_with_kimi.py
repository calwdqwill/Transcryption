#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI-обогащение транскриптов через Kimi CLI (local agent).

Вызывает 'kimi --print --quiet --yolo' для каждого нового транскрипта.
Kimi открывает файл, анализирует транскрипт и заполняет секции тезисов/стратегий/рисков.
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding for Russian output
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

WORK_DIR = r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb"


def build_prompt(md_path: Path) -> str:
    """Формирует промпт для Kimi CLI."""
    return f"""Ты — эксперт по трейдингу, арбитражу и управлению рисками с 10-летним опытом.

Твоя задача: проанализировать транскрипцию лекции и заполнить структурированные секции.

Открой файл: {md_path}

В этом файле:
1. В начале YAML frontmatter (между ---) — НЕ трогай его
2. Секция "## Транскрипт" содержит полный текст лекции — НЕ изменяй её
3. Нужно заполнить следующие пустые секции на основе транскрипта:

## Краткое описание
Напиши 2-3 предложения: о чём лекция, для кого полезна, какой уровень.

## Основные тезисы
5-7 ключевых тезисов в формате чекбоксов:
- [ ] Тезис 1
- [ ] Тезис 2
...
Будь конкретным: указывай инструменты, тикеры, цифры, временные рамки если есть.

## Стратегии / Механики
Опиши 1-3 конкретные торговые стратегии или механики, которые упоминались.
Для каждой:
- **Название:**
- **Инструменты:** что торгуется
- **Условия входа:** конкретные сигналы
- **Управление риском:** стопы, плечо, размер позиции
- **Ожидаемый результат:** профит, время удержания

## Риски и ограничения
3-5 рисков или ограничений, о которых говорилось в лекции.

ВАЖНО:
- НЕ изменяй YAML frontmatter
- НЕ изменяй секцию ## Транскрипт и текст ниже неё
- Сохрани результат обратно в тот же файл
- После сохранения выведи ТОЛЬКО одну строку: [OK] {md_path.name}
"""


def process_file(md_path: Path) -> bool:
    """Запускает Kimi CLI для обработки одного файла. Возвращает True если успешно."""
    content_before = md_path.read_text(encoding="utf-8")
    mtime_before = md_path.stat().st_mtime

    # Пропускаем если уже обогащено
    if 'status: enriched' in content_before:
        print(f"[SKIP] Уже обогащено: {md_path.name}")
        return False

    print(f"[*] Kimi анализирует: {md_path.name} ...")
    prompt = build_prompt(md_path)

    try:
        result = subprocess.run(
            ["kimi", "--print", "--quiet", "--yolo", "-p", prompt, "--work-dir", WORK_DIR],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=600,  # 10 минут на файл
        )
    except subprocess.TimeoutExpired:
        print(f"[!] Таймаут (10 мин) для: {md_path.name}")
        return False
    except FileNotFoundError:
        print(f"[!] Команда 'kimi' не найдена. Установите Kimi CLI.")
        return False
    except Exception as e:
        print(f"[!] Ошибка запуска Kimi: {e}")
        return False

    # Проверяем, изменился ли файл
    mtime_after = md_path.stat().st_mtime
    if mtime_after > mtime_before:
        print(f"[+] Обогащено Kimi: {md_path.name}")
        return True
    else:
        # Файл не изменился — возможно Kimi не смог обработать
        print(f"[?] Файл не изменился: {md_path.name}")
        if result.stdout:
            print(f"    stdout: {result.stdout.strip()[:200]}")
        if result.stderr:
            print(f"    stderr: {result.stderr.strip()[:200]}")
        return False


def main():
    parser = argparse.ArgumentParser(description="AI-обогащение транскриптов через Kimi CLI")
    parser.add_argument("--input", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw",
                        help="Папка с .md файлами")
    parser.add_argument("--limit", type=int, default=0,
                        help="Лимит файлов за один запуск (0 = все)")
    args = parser.parse_args()

    md_files = list(Path(args.input).rglob("*.md"))
    if not md_files:
        print("[!] .md файлы не найдены")
        return

    processed = 0
    for md in md_files:
        if args.limit > 0 and processed >= args.limit:
            print(f"[*] Достигнут лимит в {args.limit} файлов")
            break
        try:
            if process_file(md):
                processed += 1
        except Exception as e:
            print(f"[!] Ошибка в {md.name}: {e}")

    print(f"[+] Kimi-обогащение завершено. Обработано: {processed}")


if __name__ == "__main__":
    main()
