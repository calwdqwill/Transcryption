#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Извлечение текста из PDF в Markdown.
Для сканов требуется OCR (не реализовано в базовой версии).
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


def extract_pdf_text(pdf_path: Path) -> str:
    """Извлекает текст из PDF используя PyPDF2."""
    try:
        import PyPDF2
        reader = PyPDF2.PdfReader(str(pdf_path))
        texts = []
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text:
                texts.append(f"## Страница {i+1}\n\n{text}")
        return "\n\n".join(texts)
    except Exception as e:
        print(f"[!] PyPDF2 не справился: {e}")
        return ""


def process_pdf(pdf_path: Path, output_dir: Path) -> bool:
    txt_path = output_dir / f"{pdf_path.stem}.txt"
    md_path = output_dir / f"{pdf_path.stem}.md"

    if md_path.exists() and md_path.stat().st_size > 100:
        print(f"[SKIP] Уже обработан: {pdf_path.name}")
        return False

    print(f"[*] Обработка PDF: {pdf_path.name}")
    text = extract_pdf_text(pdf_path)

    if not text.strip():
        print(f"[!] Текст не извлечен (возможно, скан): {pdf_path.name}")
        return False

    txt_path.write_text(text, encoding="utf-8")

    today = datetime.now().strftime("%Y-%m-%d")
    md_content = f"""---
source: "{pdf_path.name}"
type: article
topic: []
tags: []
date: {today}
status: raw
---

# {pdf_path.stem}

## Краткое описание

## Содержание

{text}

## Основные тезисы
- 
- 
- 

## Стратегии / Механики

## Риски и ограничения

## Связанные заметки

## Источник
{pdf_path.name}
"""
    md_path.write_text(md_content, encoding="utf-8")
    print(f"[+] Сохранено: {md_path}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Извлечение текста из PDF")
    parser.add_argument("--input", required=True, help="Папка с PDF")
    parser.add_argument("--output", default=r"C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\pdf_texts",
                        help="Папка для результатов")
    args = parser.parse_args()

    pdfs = list(Path(args.input).glob("*.pdf"))
    if not pdfs:
        print("[!] PDF не найдены")
        sys.exit(1)

    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    processed = 0
    for pdf in pdfs:
        if process_pdf(pdf, output_dir):
            processed += 1

    print(f"[+] Обработано PDF: {processed}/{len(pdfs)}")


if __name__ == "__main__":
    main()
