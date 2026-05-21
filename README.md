# Trading Knowledge Base

База знаний по трейдингу: видео-лекции и PDF → структурированный Obsidian Vault + Kimi Code CLI Skill.

## Быстрый старт

### 1. Установка зависимостей

```powershell
pip install faster-whisper pyyaml
# Опционально: установить ripgrep для быстрого поиска
choco install ripgrep
```

### 2. Транскрипция одного видео (тест)

```powershell
cd C:\Users\viach\OneDrive\Desktop\Library\trading-kb\01-scripts
python transcribe_single.py --video "C:\Users\viach\OneDrive\Desktop\Library\Klevcov\5_я_лекция_26_марта_КРИПТОАРБИТРАЖИ_начало.mp4"
```

Результат появится в `02-raw/video_transcripts/`.

### 3. Массовая транскрипция всех видео

```powershell
python transcribe_all.py --input "C:\Users\viach\OneDrive\Desktop\Library\Klevcov" --output "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\video_transcripts"
```

### 4. Обработка PDF

```powershell
python extract_pdf.py --input "C:\Users\viach\OneDrive\Desktop\Library\Klevcov\pdf" --output "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw\pdf_texts"
```

### 5. Авто-тегирование

```powershell
python auto_tag.py --input "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw"
```

### 6. Сборка Obsidian Vault

```powershell
python build_vault.py --raw "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\02-raw" --vault "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\03-obsidian-vault"
```

### 7. Открытие в Obsidian

В Obsidian: **Open folder as vault** → выбрать `03-obsidian-vault/`.

### 8. Установка Kimi Skill

Скопируйте папку `04-kimi-skill/trading-kb/` в директорию скиллов Kimi Code CLI:

```powershell
# Путь может отличаться в зависимости от установки
copy-item -Recurse "C:\Users\viach\OneDrive\Desktop\Library\trading-kb\04-kimi-skill\trading-kb" "$env:APPDATA\kimi\skills\"
```

Или укажите путь к скиллу при запуске Kimi.

## Структура проекта

```
trading-kb/
├── 01-scripts/              # Python-скрипты
├── 02-raw/                  # Сырые тексты (gitignored)
│   ├── video_transcripts/
│   └── pdf_texts/
├── 03-obsidian-vault/       # Obsidian Vault
│   ├── 00-Inbox/
│   ├── 01-Strategy-MOEX/
│   ├── 02-Strategy-Crypto/
│   ├── 03-Strategy-Scalping/
│   ├── 04-Risk-Management/
│   ├── 05-Screeners-Tools/
│   └── 99-Meta/
└── 04-kimi-skill/           # Скилл для Kimi Code CLI
```

## Типичный рабочий процесс

1. **Добавил новое видео** → запустил `transcribe_single.py`
2. **Получил .md в 02-raw/** → запустил `auto_tag.py` для определения темы
3. **Запустил `build_vault.py`** → файл попал в нужную папку Vault
4. **Открыл Obsidian** → редактируешь заметку, заполняешь тезисы и связи
5. **Работаешь с Kimi** → задаешь вопросы по базе, получаешь стратегии с ссылками на заметки

## Требования

- Python 3.10+
- Windows 10/11
- NVIDIA GPU (рекомендуется для быстрой транскрипции)
- Obsidian
- ~6 GB свободного места (для модели Whisper large-v3)

## Примечания

- Модель `large-v3` скачивается при первом запуске (~3 GB).
- Для сканированных PDF (изображения) базовый `extract_pdf.py` не подойдет — нужен OCR (Tesseract / marker-pdf).
- Авто-тегирование — эвристическое, после него рекомендуется ручная проверка topic и tags.
