#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Транскрипция одного видео через faster-whisper.
Сохраняет чистый текст + Markdown для Obsidian Vault.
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

def transcribe_video(video_path: str, output_dir: str, model_size: str = "large-v3") -> str:
    """Транскрибирует видео и возвращает путь к .txt файлу."""
    from faster_whisper import WhisperModel

    video_path = Path(video_path).resolve()
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    # Имя выходного файла
    base_name = video_path.stem
    txt_path = output_dir / f"{base_name}.txt"
    md_path = output_dir / f"{base_name}.md"

    # Определяем устройство
    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
        compute_type = "float16" if device == "cuda" else "int8"
    except Exception:
        device = "cpu"
        compute_type = "int8"

    print(f"[*] Загрузка модели {model_size} на {device} ({compute_type})...")
    model = WhisperModel(model_size, device=device, compute_type=compute_type)

    print(f"[*] Транскрипция: {video_path.name}")
    print(f"[*] Это может занять время (зависит от длительности видео)...")

    segments, info = model.transcribe(str(video_path), beam_size=5, language="ru", condition_on_previous_text=True)

    print(f"[*] Язык: {info.language}, вероятность: {info.language_probability:.2f}")

    # Собираем чистый текст (без таймкодов)
    lines = []
    for segment in segments:
        lines.append(segment.text.strip())

    full_text = "\n".join(lines)

    # Сохраняем чистый текст
    txt_path.write_text(full_text, encoding="utf-8")
    print(f"[+] Чистый текст сохранен: {txt_path}")

    # Создаем Markdown с frontmatter для Obsidian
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
<!-- Добавьте краткое описание после просмотра/чтения -->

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
    print(f"[+] Markdown сохранен: {md_path}")

    return str(txt_path), str(md_path)


def main():
    parser = argparse.ArgumentParser(description="Транскрипция видео в текст + Markdown")
    parser.add_argument("--video", required=True, help="Путь к видео-файлу")
    parser.add_argument("--output", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\video_transcripts",
                        help="Папка для сохранения результатов")
    parser.add_argument("--model", default="large-v3", help="Размер модели Whisper (tiny, base, small, medium, large-v3)")
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(f"[!] Файл не найден: {args.video}")
        sys.exit(1)

    transcribe_video(args.video, args.output, args.model)
    print("[+] Готово!")


if __name__ == "__main__":
    main()
