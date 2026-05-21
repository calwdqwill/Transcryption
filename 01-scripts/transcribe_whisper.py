#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Транскрипция через openai-whisper (библиотека).
Обходит проблемы кодировки Windows-консоли.
"""
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime

# Fix Windows console encoding
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import whisper


def transcribe_video(video_path: str, output_dir: str, model_name: str = "base") -> str:
    video_path = Path(video_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    base_name = video_path.stem
    txt_path = output_dir / f"{base_name}.txt"
    md_path = output_dir / f"{base_name}.md"

    print(f"[*] Загрузка модели {model_name}...")
    model = whisper.load_model(model_name)

    print(f"[*] Транскрипция: {video_path.name}")
    print(f"[*] Это может занять несколько минут...")

    result = model.transcribe(str(video_path), language="ru", verbose=False)

    # Собираем чистый текст
    segments = result.get("segments", [])
    lines = [seg["text"].strip() for seg in segments]
    full_text = "\n".join(lines)

    # Сохраняем чистый текст
    txt_path.write_text(full_text, encoding="utf-8")
    print(f"[+] Чистый текст: {txt_path}")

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

# {base_name}

## Краткое описание

## Транскрипт

{full_text}

## Основные тезисы
- 
- 
- 

## Стратегии / Механики

## Риски и ограничения

## Связанные заметки

## Источник
{video_path.name}
"""
    md_path.write_text(md_content, encoding="utf-8")
    print(f"[+] Markdown: {md_path}")

    return str(txt_path), str(md_path)


def main():
    parser = argparse.ArgumentParser(description="Транскрипция через openai-whisper")
    parser.add_argument("--video", required=True, help="Путь к видео")
    parser.add_argument("--output", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\video_transcripts",
                        help="Папка для результатов")
    parser.add_argument("--model", default="base", help="Размер модели (tiny, base, small, medium, large)")
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(f"[!] Файл не найден: {args.video}")
        sys.exit(1)

    transcribe_video(args.video, args.output, args.model)
    print("[+] Готово!")


if __name__ == "__main__":
    main()
