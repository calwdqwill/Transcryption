#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Пересоздаёт .md файлы из .txt с правильной структурой."""
import sys
import io
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

txt_dir = Path(r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\video_transcripts")
video_dir = Path(r"C:\Users\viach\OneDrive\Desktop\Library\Klevcov")
today = datetime.now().strftime("%Y-%m-%d")

for txt_path in sorted(txt_dir.glob("*.txt")):
    stem = txt_path.stem
    md_path = txt_dir / f"{stem}.md"

    # Находим соответствующее видео
    video_candidates = list(video_dir.glob(f"{stem}.*"))
    video_name = video_candidates[0].name if video_candidates else f"{stem}.mp4"

    full_text = txt_path.read_text(encoding="utf-8")

    md_content = f"""---
source: "{video_name}"
type: transcript
topic: []
tags: []
date: {today}
status: raw
---

# {stem}

> **Статус:** 🔄 Транскрипция готова. Тезисы и стратегии — через Kimi AI.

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
- Видео: `{video_name}`
- Дата обработки: {today}
"""

    md_path.write_text(md_content, encoding="utf-8")
    print(f"[+] Пересоздано: {md_path.name}")
