# Ace Fox

Самодельный веб-браузер на Python (PyQt6 + QtWebEngine). Написан с нуля.

## Возможности

- Вкладки и адресная строка на основе Chromium (QtWebEngine)
- Тёмная тема
- Блокировщик рекламы
- Пользовательские скрипты (`userscripts/`)
- Расширения (`extensions/`)
- История, закладки, плейлист
- Голосовой ввод (`speech.wav` — генерируется на лету)
- Встроенные страницы: стартовая (`start.html`), облако (`cloud.html`), плеер (`music.html`), стрим (`browstrim.html` через локальный HTTP-сервер на портах 8050–8059)

## Скачать

- **Готовый `.exe` (Windows):** [Скачать Ace Fox.exe](https://github.com/arvenik/brawser-ace-fox-/releases/download/1.3/Ace.Fox.exe) · [все релизы](https://github.com/arvenik/brawser-ace-fox-/releases/latest)
- **Исходники (ZIP):** [main.zip](https://github.com/arvenik/brawser-ace-fox-/archive/refs/heads/main.zip)

## Установка и запуск из исходников

```bash
pip install PyQt6 PyQt6-WebEngine
python browser.py
```

## Сборка в .exe

```bash
pip install pyinstaller
pyinstaller "Ace Fox.spec"
```

Готовый файл появится в `dist/`.

## Структура

| Путь | Назначение |
|------|------------|
| `browser.py` | Основной код браузера |
| `Ace Fox.spec` | Конфиг PyInstaller |
| `start.html`, `splash.html`, `cloud.html`, `music.html`, `browstrim.html` | Встроенные страницы |
| `extensions/`, `userscripts/` | Расширения и пользовательские скрипты |
| `music/` | Музыка для встроенного плеера |
| `cloud/` | Данные встроенного облака |

## Данные

Файлы `account.json`, `session.json`, `history.json`, `settings.json` и `speech.wav` — рабочие данные приложения, они тоже лежат в репозитории.