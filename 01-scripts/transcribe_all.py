#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Массовая транскрипция всех видео в папке через openai-whisper.
Пропускает уже обработанные файлы (проверяет наличие .txt).
"""
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding for Russian output
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import whisper


def find_videos(folder: str, extensions=('.mp4', '.mov', '.avi', '.mkv')):
    folder = Path(folder)
    files = []
    for ext in extensions:
        files.extend(folder.glob(f'*{ext}'))
        files.extend(folder.glob(f'**/*{ext}'))
    return sorted(set(files))


def transcribe_video(video_path: Path, output_dir: Path, model) -> bool:
    txt_path = output_dir / f"{video_path.stem}.txt"
    md_path = output_dir / f"{video_path.stem}.md"

    if txt_path.exists() and txt_path.stat().st_size > 100:
        print(f"[SKIP] Уже транскрибировано: {video_path.name}")
        return False

    print(f"[*] Обработка: {video_path.name}")
    try:
        result = model.transcribe(str(video_path), language="ru", verbose=False)
        segments = result.get("segments", [])
        lines = [seg["text"].strip() for seg in segments]
        full_text = "\n".join(lines)

        # Сохраняем чистый текст
        txt_path.write_text(full_text, encoding="utf-8")

        # Markdown с frontmatter
        today = datetime.now().strftime("%Y-%m-%d")
        md_content = f"""---
source: "{video_path.name}"
type: transcript
topic: []
tags: []
date: {today}
status: raw
---

# {video_path.stem}

> **Статус:** 🔄 Транскрипция готова. Тезисы и стратегии — автоматически (AI) или вручную.

## Краткое описание
_(краткое резюме содержания — 2-3 предложения)_

## Основные тезисы
- [ ] 
- [ ] 
- [ ] 
- [ ] 
- [ ] 

## Стратегии / Механики

### Стратегия 1: ___
- **Инструменты:** 
- **Условия входа:** 
- **Управление риском:** 
- **Ожидаемый результат:** 

### Стратегия 2: ___
- **Инструменты:** 
- **Условия входа:** 
- **Управление риском:** 
- **Ожидаемый результат:** 

## Риски и ограничения
- 
- 
- 

## Транскрипт

{full_text}

## Связанные заметки

## Источник
- Видео: `{video_path.name}`
- Дата обработки: {today}
"""
        md_path.write_text(md_content, encoding="utf-8")
        print(f"[+] Сохранено: {md_path}")
        return True
    except Exception as e:
        print(f"[!] Ошибка при обработке {video_path.name}: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Массовая транскрипция видео")
    parser.add_argument("--input", required=True, help="Папка с видео")
    parser.add_argument("--output", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\video_transcripts",
                        help="Папка для результатов")
    parser.add_argument("--model", default="base", help="Размер модели (tiny, base, small, medium, large)")
    parser.add_argument("--limit", type=int, default=0, help="Макс. количество видео для обработки (0 = все)")
    args = parser.parse_args()

    videos = find_videos(args.input)
    if not videos:
        print("[!] Видео не найдены")
        sys.exit(1)

    print(f"[*] Найдено видео: {len(videos)}")
    if args.limit > 0:
        print(f"[*] Лимит обработки: {args.limit} видео")
    print(f"[*] Загрузка модели {args.model}...")
    model = whisper.load_model(args.model)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    processed = 0
    for video in videos:
        if args.limit > 0 and processed >= args.limit:
            print(f"[*] Достигнут лимит в {args.limit} видео, остановка")
            break
        if transcribe_video(video, output_dir, model):
            processed += 1

    print(f"[+] Обработано новых файлов: {processed}/{len(videos)}")


if __name__ == "__main__":
    main()
