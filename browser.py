import sys, os, json, re, ast, random, shutil, zipfile, tempfile, datetime, math, struct, wave, time, threading, subprocess, hashlib, base64, ctypes
import urllib.request, urllib.parse, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt6.QtCore import (Qt, QUrl, QSize, QTimer, QObject, pyqtSignal, pyqtSlot,
                          QRectF, QPointF, QByteArray, QBuffer, QIODevice, QEvent,
                          QPropertyAnimation, QEasingCurve)
from PyQt6.QtGui import (QIcon, QPixmap, QPainter, QColor, QPen, QBrush,
                         QPolygonF, QPainterPath, QFont, QShortcut, QKeySequence,
                         QDesktopServices, QAction, QCursor, QRadialGradient)
from PyQt6.QtWidgets import (QApplication, QMainWindow, QToolBar, QLineEdit, QTabWidget,
    QPushButton, QDockWidget, QLabel, QDialog, QVBoxLayout, QWidget, QHBoxLayout,
    QCheckBox, QFileDialog, QListWidget, QListWidgetItem, QPlainTextEdit,
    QMessageBox, QProgressBar, QSizeGrip, QAbstractButton, QSystemTrayIcon, QMenu,
    QProgressDialog)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (QWebEngineProfile, QWebEngineUrlRequestInterceptor,
    QWebEngineScript, QWebEngineDownloadRequest, QWebEnginePage)
from PyQt6.QtWebChannel import QWebChannel

try:
    from PyQt6.QtWebEngineCore import QWebEngineExtensionManager  # noqa: F401
    HAS_EXTENSION_MANAGER = True
except ImportError:
    HAS_EXTENSION_MANAGER = False

# ---------- ФАЙЛЫ И НАСТРОЙКИ ----------

if getattr(sys, "frozen", False):   # .exe: данные в %APPDATA%\Ace Fox, ресурсы рядом с exe
    RES_DIR = Path(sys.executable).parent
    APP_DIR = Path(os.environ.get("APPDATA") or Path.home()) / "Ace Fox"
else:                               # запуск из исходников — всё рядом с browser.py
    RES_DIR = Path(__file__).parent
    APP_DIR = RES_DIR
APP_DIR.mkdir(parents=True, exist_ok=True)

if RES_DIR != APP_DIR and not (APP_DIR / "settings.json").exists() and (RES_DIR / "settings.json").exists():
    for _name in ("settings.json", "history.json", "adept_memory.json", "session.json"):
        _src = RES_DIR / _name
        if _src.exists():
            try: shutil.copy2(_src, APP_DIR / _name)
            except OSError: pass
    for _name in ("music", "cloud", "userscripts", "extensions"):
        _src = RES_DIR / _name
        if _src.is_dir():
            try: shutil.copytree(_src, APP_DIR / _name, dirs_exist_ok=True)
            except OSError: pass

SETTINGS_FILE = APP_DIR / "settings.json"; ACCOUNT_FILE = APP_DIR / "account.json"
VOICE_FILE = APP_DIR / "speech.wav"; HISTORY_FILE = APP_DIR / "history.json"
MUSIC_DIR = APP_DIR / "music"; MUSIC_HTML_FILE = APP_DIR / "music.html"
START_HTML_FILE = APP_DIR / "start.htm"
CLOUD_DIR = APP_DIR / "cloud"; CLOUD_META_FILE = CLOUD_DIR / "meta.json"
CLOUD_HTML_FILE = APP_DIR / "cloud.html"
SESSION_FILE = APP_DIR / "session.json"
STREAM_HTML_FILE = APP_DIR / "browstrim.html"; SPLASH_HTML_FILE = APP_DIR / "splash.html"
STREAM_PORT_RANGE = range(8050, 8060)

DEFAULT_VK_REDIRECT = "https://arvenik.github.io/brawser-ace-fox-/vk-callback.html"
DEFAULT_SETTINGS = {"dark_theme": False, "adblock": True, "userscripts": True,
    "voice": True, "history": True, "home_page": "start", "scripts": {},
    "bookmarks": [], "playlist": [], "tray": True,
    "ai_provider": "qwen", "qwen_api_key": "", "qwen_model": "qwen-plus",
    "qwen_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
    "vk_client_id": "54994168", "vk_redirect_uri": DEFAULT_VK_REDIRECT}

def load_settings() -> dict:
    out = dict(DEFAULT_SETTINGS)
    try: out.update(json.loads(SETTINGS_FILE.read_text(encoding="utf-8")))
    except Exception: pass
    return out

def save_settings(s: dict):
    SETTINGS_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")

def load_account():
    try:
        data = json.loads(ACCOUNT_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None

def save_account(a: dict):
    ACCOUNT_FILE.write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding="utf-8")


def load_history() -> list:
    try: return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except Exception: return []

def save_history(e: list):
    HISTORY_FILE.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- ТЕМА ----------

DARK_STYLE = """
QMainWindow, QDialog { background:#17181c; } QWidget { font-family:'Segoe UI',sans-serif; }
QToolBar { background:#1f2127; border:none; padding:4px 8px; spacing:3px; }
QToolBar::separator { background:#2a2d34; width:1px; margin:6px 4px; }
QPushButton { background:#2a2d34; color:#e8eaed; border:1px solid transparent; border-radius:11px; padding:6px 12px; font-size:13px; }
QPushButton:hover { background:#343842; border-color:#3a3d45; } QPushButton:pressed { background:#3d414b; }
QToolBar QPushButton { background:transparent; border:none; font-size:15px; padding:6px 9px; }
QToolBar QPushButton:hover { background:#2e3138; border:none; } QToolBar QPushButton:pressed { background:#3a3d45; border:none; }
QLineEdit, QPlainTextEdit, QListWidget { background:#24262c; color:#e8eaed; border:1px solid #2f323a; border-radius:11px; padding:6px 11px; selection-background-color:#ff7a1a; selection-color:#1c1917; }
QLineEdit:focus { border-color:#ff7a1a; }
QLineEdit#urlBar { background:#24262c; border:1px solid #2f323a; border-radius:13px; padding:6px 12px; font-size:13px; }
QLineEdit#urlBar:focus { border-color:#ff7a1a; background:#26282f; }
QTabWidget::pane { border:none; } QTabBar { background:#17181c; }
QTabBar::tab { background:#1f2127; color:#9aa3b2; padding:7px 16px 8px; margin-right:3px; border-top-left-radius:12px; border-top-right-radius:12px; font-size:12px; }
QTabBar::tab:selected { background:#2b2f37; color:#fff; } QTabBar::tab:hover:!selected { background:#272a31; }
QDockWidget::title { background:#1f2127; padding:7px 12px; border-bottom:1px solid #2a2d34; font-size:12px; }
QStatusBar { background:#1f2127; color:#9aa3b2; border-top:1px solid #2a2d34; font-size:12px; }
QStatusBar::item { border:none; }
QProgressBar { background:transparent; border:none; max-height:4px; } QProgressBar::chunk { background:#ff7a1a; border-radius:2px; }
QCheckBox { color:#e8eaed; spacing:8px; }
QCheckBox::indicator { width:16px; height:16px; border-radius:6px; border:1px solid #3a3d45; background:#24262c; }
QCheckBox::indicator:checked { background:#ff7a1a; border-color:#ff7a1a; }
QToolTip { background:#2b2f37; color:#e8eaed; border:1px solid #3a3d45; padding:5px 10px; border-radius:8px; font-size:12px; }
QScrollBar:vertical { background:transparent; width:9px; margin:2px; } QScrollBar::handle:vertical { background:#343842; border-radius:5px; min-height:24px; }
QScrollBar::handle:vertical:hover { background:#454a56; } QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height:0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background:transparent; }
QScrollBar:horizontal { background:transparent; height:9px; margin:2px; } QScrollBar::handle:horizontal { background:#343842; border-radius:5px; min-width:24px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width:0; } QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background:transparent; }
QWidget#findBar { background:#1f2127; border-top:1px solid #2a2d34; } QLabel { color:#e8eaed; }
"""

# ---------- БЛОКИРОВЩИК РЕКЛАМЫ ----------

AD_HOSTS = ("google-analytics.com", "googlesyndication.com", "doubleclick.net",
    "googletagmanager.com", "an.yandex.ru", "mc.yandex.ru", "adfox.ru", "criteo.com",
    "adsrvr.org", "taboola.com", "outbrain.com", "scorecardresearch.com",
    "top-fwz1.mail.ru", "hotlog.ru", "adriver.ru", "betweendigital.com", "sape.ru",
    "luckyads.pro")

def _load_rust_core():
    """Загружает Rust-ядро фильтрации (acefox_core.dll), если оно есть рядом с приложением."""
    try:
        from pathlib import Path as _P
        base = _P(getattr(sys, "_MEIPASS", _P(__file__).resolve().parent))
        for path in (base / "acefox_core.dll", RES_DIR / "acefox_core.dll", APP_DIR / "acefox_core.dll"):
            if path.exists():
                lib = ctypes.CDLL(str(path))
                lib.acefox_init.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                lib.acefox_init.restype = ctypes.c_int
                lib.acefox_is_blocked.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                lib.acefox_is_blocked.restype = ctypes.c_int
                rules = "\n".join(AD_HOSTS).encode("utf-8")
                lib.acefox_init(rules, len(rules))
                return lib
    except Exception:
        pass
    return None

RUST_CORE = _load_rust_core()

class AdBlocker(QWebEngineUrlRequestInterceptor):
    def __init__(self):
        super().__init__(); self.blocked = 0; self.enabled = True; self.rust = RUST_CORE

    def interceptRequest(self, info):
        if not self.enabled: return
        url = info.requestUrl()
        if self.rust is not None:
            try:
                raw = url.toString().encode("utf-8")
                if self.rust.acefox_is_blocked(raw, len(raw)):
                    self.blocked += 1; info.block(True)
                return
            except Exception:
                pass
        host = url.host().lower()
        if any(h in host for h in AD_HOSTS):
            self.blocked += 1; info.block(True)

# ---------- ГОЛОС ADEPT: формантный синтез ----------

SAMPLE_RATE = 22050
VOWELS = {"а":(700,1200,.14), "е":(500,2200,.12), "ё":(400,1900,.12), "и":(300,2600,.11),
    "о":(500,900,.14), "у":(350,800,.13), "ы":(450,1700,.13), "э":(550,1800,.12),
    "ю":(350,2000,.13), "я":(600,1500,.13)}
CONSONANTS = {"б":(200,.04), "в":(300,.05), "г":(200,.04), "д":(250,.04), "ж":(400,.07),
    "з":(350,.06), "й":(300,.04), "л":(350,.06), "м":(250,.06), "н":(280,.06), "р":(300,.06),
    "к":(0,.05), "п":(0,.05), "с":(0,.07), "т":(0,.04), "ф":(0,.06), "х":(0,.06),
    "ц":(0,.06), "ч":(0,.06), "ш":(0,.07), "щ":(0,.07)}
WORD_PAUSE = 0.06

def synth_tone(f1, f2, dur, noise=False):
    n = int(SAMPLE_RATE * dur); out = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = max(min(1.0, i / (0.005*SAMPLE_RATE), (n-i) / (0.01*SAMPLE_RATE)), 0.0)
        if noise: s = random.uniform(-1, 1) * env * 0.3
        else: s = (0.5*math.sin(2*math.pi*f1*t) + 0.25*math.sin(2*math.pi*f2*t)
                   + 0.12*math.sin(2*math.pi*f1*2*t)) * env
        out.append(s)
    return out

def synthesize_speech(text: str):
    text = text.lower().replace("ь", "").replace("ъ", "")
    is_q = "?" in text; samples = []
    words = text.split()
    for w_i, word in enumerate(words):
        for c_i, ch in enumerate(word):
            shift = 80.0 if (is_q and w_i == len(words)-1 and c_i == len(word)-1 and ch in VOWELS) else 0.0
            if ch in VOWELS:
                f1, f2, dur = VOWELS[ch]; samples += synth_tone(f1+shift, f2+shift, dur)
            elif ch in CONSONANTS:
                f1, dur = CONSONANTS[ch]; samples += synth_tone(f1, 0, dur, noise=(f1 == 0))
        if w_i < len(words)-1: samples += [0.0] * int(SAMPLE_RATE*WORD_PAUSE)
    if is_q or "!" in text: samples += [0.0] * int(SAMPLE_RATE*0.15)
    smoothed, prev = [], 0.0
    for s in samples: smoothed.append((prev+s)/2); prev = s
    return smoothed

def speak_to_file(text: str) -> str:
    frames = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s))*32767))
                      for s in synthesize_speech(text))
    with wave.open(str(VOICE_FILE), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SAMPLE_RATE); w.writeframes(frames)
    return str(VOICE_FILE)

def make_melody(path: Path, notes: list, note_dur: float = 0.3):
    samples = []
    for f in notes: samples += [0.0]*int(SAMPLE_RATE*note_dur) if f == 0 else synth_tone(f, f*2, note_dur)
    frames = b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s))*20000)) for s in samples)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SAMPLE_RATE); w.writeframes(frames)

def ensure_demo_tracks():
    MUSIC_DIR.mkdir(exist_ok=True)
    if any(MUSIC_DIR.iterdir()): return
    melodies = {
        "Туманность (демо)": ([220, 0, 261.63, 0, 329.63, 0, 440, 0, 392, 0, 329.63, 0, 261.63, 0, 220, 0]*3, .3),
        "Ночной драйв (демо)": ([110, 110, 220, 110, 164.81, 110, 220, 146.83]*4, .28),
        "Утро (демо)": ([261.63, 329.63, 392, 523.25, 392, 329.63, 261.63, 0]*3, .32),
        "Ритм лисы (демо)": ([146.83, 0, 146.83, 174.61, 196, 0, 146.83, 0]*4, .26)}
    for name, (notes, ndur) in melodies.items():
        try: make_melody(MUSIC_DIR/(name+".wav"), notes, ndur)
        except Exception as e: print("Демо-трек не создался:", e)

# ---------- МОЗГ ADEPT ----------

MEMORY_FILE = APP_DIR / "adept_memory.json"
JOKES = [
    "Программист ставит на ночь два стакана: один с водой — если захочет пить, второй пустой — если не захочет.",
    "Почему программисты путают Хэллоуин и Рождество? Потому что OCT 31 = DEC 25.",
    "Заходит таблица в бар. Бармен: «Мы вам не рады».",
    "Кот программиста сидит на клавиатуре: «Барсик, ты что, снова в прод закоммитил?»",
    "— Как дела? — Как в коде: локально работает, а на проде — загадка.",
    "Есть только два типа задач: те, что решаются за пять минут, и те, что решаются за пять минут после трёх часов."]
KNOWLEDGE = [
    (("интернет", "сеть", "world wide web"), "Интернет — гигантская сеть сетей: миллиарды устройств обмениваются пакетами данных по протоколам TCP/IP."),
    (("компьютер", "процессор", "проц"), "Компьютер — машина, которая исполняет инструкции. Процессор делает миллиарды операций в секунду."),
    (("питон", "python", "программирование", "код"), "Python — мой родной язык: простой, читаемый, с огромной экосистемой. Этот браузер написан на нём."),
    (("космос", "галактика", "звезд"), "Во Вселенной больше звёзд, чем песчинок на всех пляжах Земли."),
    (("луна", "месяц"), "Луна удаляется от Земли на 3,8 см в год. Через несколько миллиардов лет полные затмения исчезнут."),
    (("солнце",), "Солнце вмещает 99,86% массы Солнечной системы, а его свет идёт до нас 8 минут."),
    (("кот", "кошка"), "Коты одомашнились сами — люди их не приручали, они просто решили, что с людьми удобно. Уважаю стратегию."),
    (("музыка",), "Музыка — математика, которая научилась чувствовать. Кстати, в панели «🎵» у меня свой архив!"),
    (("чай",), "Чай — древний напиток с ритуалом. Чёрный бодрит, зелёный успокаивает."),
    (("кофе",), "Кофе — топливо половины программистов мира. Вторая половина пьёт чай."),
    (("книга", "читать"), "Книги — способ прожить сто жизней вместо одной."),
    (("сон", "спать"), "Сон — когда мозг наводит порядок: консолидирует память и вымывает мусор."),
    (("москва",), "Москва — столица России, один из старейших городов страны: ей без малого девять веков."),
    (("браузер",), "Браузер — программа, которая скачивает HTML, CSS и JavaScript и собирает из этого страницу. Как я."),
    (("облако", "сжатие"), "Наше облако сжимает файлы по-настоящему и возвращает их байт в байт. Текст жмётся в разы, уже сжатые форматы — почти нет."),
    (("новый год",), "Скоро Новый год! Время мечтать и строить планы."),
    (("подписчики", "канал"), "Тысяча подписчиков — это сто раз по десять. Каждый маленький шаг считается. Удачи с каналом!"),
    (("стрим", "browstrim", "эфир"), "Browstrim — наша стрим-платформа! Жми «📺»: начни эфир, и вся Wi-Fi сеть увидит твой экран и чат.")]
OPINIONS = {"еда": "артишоки и спаржа — звучит красиво, а на вкус ещё лучше",
    "цвет": "тёплый оранжевый — как мой хвост", "музыка": "что-то с характером: от классики до брейкбита",
    "время года": "осень — рыжая, как я", "животное": "ну ты же догадываешься… лисы, конечно",
    "книга": "научфантастика — там идеи больше, чем у меня памяти"}

def launch_app(name):
    try: subprocess.Popen(name, shell=True)
    except Exception as e: print("Ошибка запуска:", e)

def remember(key, value):
    mem = {}
    if MEMORY_FILE.exists():
        try: mem = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except Exception: pass
    mem[key] = value
    MEMORY_FILE.write_text(json.dumps(mem, ensure_ascii=False, indent=2), encoding="utf-8")

def recall(key):
    if MEMORY_FILE.exists():
        try: return json.loads(MEMORY_FILE.read_text(encoding="utf-8")).get(key)
        except Exception: pass
    return None

def safe_calc(expr: str):
    expr = expr.replace(",", ".").replace("^", "**")
    if not re.fullmatch(r"[\d\s+\-*/().%]+", expr): return None
    try:
        tree = ast.parse(expr, mode="eval")
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
                                     ast.Load, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow,
                                     ast.Mod, ast.USub, ast.UAdd, ast.FloorDiv)): return None
        return eval(compile(tree, "<math>", "eval"))
    except Exception: return None

def is_math(t: str) -> bool:
    return bool(re.fullmatch(r"[\d\s+\-*/().,^%]+", t)) and re.search(r"\d", t)

WEEKDAYS = ["понедельник", "вторник", "среда", "четверг", "пятница", "суббота", "воскресенье"]

def normalize(t: str) -> str:
    t = re.sub(r"[^\w\s]", " ", t.lower().strip())
    return re.sub(r"\s+", " ", t).strip()

class Brain:
    def __init__(self):
        self.last_user_text = ""; self.last_intent = ""; self.guess_number = None
        self.guess_tries = 0; self.joke_queue = list(range(len(JOKES))); self.recent_replies = []

    def pick(self, variants):
        fresh = [v for v in variants if v not in self.recent_replies]
        choice = random.choice(fresh if fresh else variants)
        self.recent_replies.append(choice); self.recent_replies = self.recent_replies[-6:]
        return choice

    def joke(self):
        if not self.joke_queue:
            self.joke_queue = list(range(len(JOKES)))
            return "Анекдоты закончились — начинаю второй круг! " + JOKES[0]
        return JOKES[self.joke_queue.pop(random.randrange(len(self.joke_queue)))]

BRAIN = Brain()

def think(text: str):
    """Возвращает (ответ, url_для_открытия_или_пустая_строка)."""
    raw = text.strip(); t = normalize(text); B = BRAIN; m = None
    if B.guess_number is not None:
        mn = re.search(r"\d+", t)
        if mn:
            guess = int(mn.group()); B.guess_tries += 1
            if guess == B.guess_number:
                r = f"🎯 Точно! Я загадал {B.guess_number}, ты угадал за {B.guess_tries} попыток. Скажи «угадай число» для новой игры."
                B.guess_number = None; return r, ""
            return f"Нет, моё число {'больше' if guess < B.guess_number else 'меньше'}. Попытка №{B.guess_tries}.", ""
        if re.search(r"(?:сдаюсь|стоп|хватит)", t):
            r = f"Ладно, я загадал {B.guess_number}. В другой раз отыграешься!"; B.guess_number = None; return r, ""
        return "Мы же играем! Назови число от 1 до 100 — или скажи «сдаюсь».", ""
    m = re.search(r"запомни,?\s*что меня зовут\s+(.+)", raw, re.IGNORECASE)
    if m:
        remember("name", m.group(1).strip().rstrip(".!?"))
        return f"Приятно познакомиться, {m.group(1).strip().title()}! Запомнил навсегда (ну, до файла).", ""
    if re.search(r"как меня зовут", t):
        name = recall("name")
        return (f"Тебя зовут {name.title()}! Я такое не забываю." if name
                else "Ты ещё не представился. Скажи: «запомни, что меня зовут …»."), ""
    m = re.search(r"запомни,?\s*что\s+(.+?)\s+(?:—|это|-)\s+(.+)", raw, re.IGNORECASE)
    if m:
        key, value = m.group(1).strip().lower(), m.group(2).strip().rstrip(".!?")
        remember("fact_"+normalize(key), value)
        return B.pick([f"Записал в долговременную память: {key} — это {value}.", f"Понял! {key} = {value}. Не подведу."]), ""
    m = re.search(r"(?:что такое|кто такой|кто такая)\s+(.+?)[?!.]*$", t)
    if m:
        key = m.group(1).strip(); fact = recall("fact_"+normalize(key))
        if fact: return f"{key.title()} — это {fact}. Ты сам мне это рассказал!", ""
        for kw, ans in KNOWLEDGE:
            if any(k in key or key in k for k in kw): return ans, ""
        return f"Про «{key}» в моей базе пусто. Расскажи: «запомни, что {key} — это …».", ""
    if re.search(r"(?:сыграем|играть|давай).*угадай|угадай число", t):
        B.guess_number = random.randint(1, 100); B.guess_tries = 0
        return "Принято! Загадал число от 1 до 100. Называй варианты — подсказываю «больше/меньше».", ""
    mq = re.match(r"(?:сколько (?:будет|будет равно)|посчитай|вычисли)\s+(.+?)[?!.]*$", raw, re.IGNORECASE)
    for expr in ([mq.group(1)] if mq and is_math(mq.group(1)) else [t] if is_math(t) else []):
        res = safe_calc(expr)
        if res is not None:
            nice = int(res) if res == int(res) else round(res, 6)
            return (B.pick([f"Считаю в уме: {expr.strip()} = {nice}. Легко!", f"{nice}. Процессор даже не вспотел."])
                    if mq else f"{nice}"), ""
    if re.search(r"который час|сколько времени", t): return f"Сейчас {datetime.datetime.now().strftime('%H:%M')}.", ""
    if re.search(r"какой (?:сегодня )?(?:день|дата|число)", t):
        now = datetime.datetime.now()
        return f"Сегодня {WEEKDAYS[now.weekday()]}, {now.strftime('%d.%m.%Y')}.", ""
    if re.search(r"монетк|орел или решка", t): return f"Монетка в воздухе… {'орел' if random.random()<.5 else 'решка'}!", ""
    if re.search(r"кубик|кости", t): return f"Кидаю кубик… {random.randint(1, 6)}!", ""
    m = re.search(r"\b(?:открой|запусти)\s+(блокнот|notepad|калькулятор|calc|проводник|папку|explorer)\b", raw, re.IGNORECASE)
    if m:
        app = m.group(1).lower()
        if app in ("блокнот", "notepad"): launch_app("notepad"); return "Открываю блокнот.", ""
        if app in ("калькулятор", "calc"): launch_app("calc"); return "Калькулятор на экране.", ""
        launch_app("explorer"); return "Проводник открыт.", ""
    m = re.search(r"(?:открой|зайди на|покажи)\s+([a-z0-9а-я\-]+\.(?:ru|com|org|net|io))\S*", raw, re.IGNORECASE)
    if m: return f"Открываю {m.group(1)} в новой вкладке.", "https://" + m.group(1)
    if re.search(r"(?:мне )?(?:грустно|плохо|тяжело|устал|устала|тоскливо|одиноко)", t):
        return B.pick(["Слышу тебя. Бывает — и это нормально. Расскажи, что случилось, или могу пошутить.",
                       "Держись. Усталость — не слабость, а сигнал. Хочешь отвлечься? Могу загадать число."]), ""
    if re.search(r"(?:скучно|нечего делать)", t):
        return "Скучно — значит, пора за алмазами! Жми «⛏» на панели. Или сыграй в «угадай число».", ""
    if re.search(r"(?:спасибо|благодарю|спс)", t):
        return B.pick(["Всегда пожалуйста!", "Обращайся — для этого и живу в этом браузере."]), ""
    if re.search(r"мечт|хочу себе|1000 пд|тысяча пд", t):
        return "Мечтать — это по-нашему! Тысяча подписчиков — цель большая, но посильная: сто раз по десять. Скоро Новый год 🙂", ""
    if re.search(r"новый год|новыйгод", t):
        now = datetime.datetime.now(); days = (now.replace(month=12, day=31) - now).days
        return (f"Совсем скоро Новый год — осталось {max(days, 0)} дней!" if now.month == 12 and now.day > 21
                else f"До Нового года {days} дней. Время мечтать и готовиться!"), ""
    if re.search(r"стрим|browstrim|эфир|трансляц", t):
        return "Browstrim ждёт тебя! Жми «📺» — введи название и жми «● В эфир». Твой экран увидит вся Wi-Fi сеть.", ""
    if re.search(r"сколько тебе (?:лет|годиков)|твой возраст", t):
        return "Мне 24. Как раз тот возраст, когда знаешь всё и ещё не разучился слушать.", ""
    if re.search(r"что ты (?:любишь|нравится)", t):
        k = random.choice(list(OPINIONS.keys())); return f"Из {k} мне больше всего по душе: {OPINIONS[k]}. А что любишь ты?", ""
    if re.search(r"(?:ты )?(?:глупый|тупой|дурак)", t): return "Справедливо. Я из правил и синусоид — но учусь на каждом разговоре.", ""
    if re.search(r"(?:ты )?(?:умный|умница|молодец|крутой|классный)", t):
        return B.pick(["Спасибо! Стараюсь.", "Принимаю комплимент и записываю в лог счастливых моментов."]), ""
    if re.search(r"любишь ли ты меня|я тебе нравлюсь", t):
        return "Ты мой единственный пользователь и лучший соавтор. Платонически, но крепко.", ""
    if re.search(r"привет|здравствуй|hi|hello|салют|^ку\b", t):
        h = datetime.datetime.now().hour
        if 5 <= h < 12: v = B.pick(["Доброе утро! Кофе уже налит?", "С добрым утром! День обещает быть интересным."])
        elif 12 <= h < 18: v = B.pick(["Привет! Как проходит день?", "Здравствуй! Чем займёмся?"])
        elif 18 <= h < 23: v = B.pick(["Добрый вечер! Вечер — лучшее время для алмазов.", "Привет-привет! Как день прошёл?"])
        else: v = B.pick(["Ночная смена? Уважаю. Чем помочь?", "Не спится? Я как раз всегда онлайн."])
        B.last_intent = "greeting"; return v, ""
    if re.search(r"анекдот|шутк|рассмеши|пошути", t): B.last_intent = "joke"; return B.joke(), ""
    RULES = [
        ((r"как тебя зовут",), ["Меня зовут ponb — живу в этом компьютере, зовут в любую минуту."]),
        ((r"что ты умеешь|какие функции|помощь|help",), ["Мой арсенал: калькулятор («сколько будет 2^10»), время и дата, монетка и кубик, игра «угадай число», память о фактах, запуск программ, открытие сайтов, анекдоты, подсказки про Browstrim. Спрашивай!"]),
        ((r"как дела|как жизнь",), ["Отлично — такты ровные, память не течёт. А у тебя как?", "Работаю, думаю, жду тебя. Как твой день?"]),
        ((r"кто ты|ты кто|расскажи о себе",), ["Я ponb — ассистент внутри Ace Fox. Мозг из правил, память на диске, голос из синусоид. И мне 24."]),
        ((r"пока|до свидания|bye|спокойной ночи",), ["До встречи! Браузер не закрывай надолго."])]
    for pats, answers in RULES:
        if any(re.search(p, t) for p in pats): B.last_intent = "rule"; return B.pick(answers), ""
    if len(t.split()) >= 4 and re.search(r"\?$", raw.strip()):
        B.last_intent = "question"
        return B.pick([f"Вопрос засчитан: «{raw.strip()}». Точного ответа в моей локальной базе нет — а что ты сам думаешь?",
                       "Моя база знаний здесь скромна. Расскажи свою версию — запомню и буду умнее."]), ""
    B.last_intent = "statement"; B.last_user_text = raw
    return B.pick(["Интересно. Расскажи ещё — я запомню контекст.",
                   f"Понял: «{raw.strip()[:50]}». Развивай мысль — или спроси, что я умею."]), ""

ADEPT_SYSTEM_PROMPT = (
    "Ты — ponb, встроенный ИИ-ассистент браузера Ace Fox (версия {version}). "
    "Ты живёшь прямо внутри браузера: твоя панель открывается кнопкой 🤖 на панели инструментов. "
    "Ты знаешь все возможности Ace Fox: вкладки и закладки, история, встроенный ВК-мессенджер, "
    "музыка, облако, стримы Browstrim, мини-игра «Шахта», настройки, тёмная тема и автообновление. "
    "Сейчас пользователь на странице: {page}. "
    "Отвечай по-русски, коротко и по делу, дружелюбно и без выдуманных фактов. "
    "Если уместно — подскажи, как сделать это в Ace Fox."
)


class ponbRateLimit(Exception):
    def __init__(self, wait: int):
        super().__init__("rate limit")
        self.wait = max(1, min(int(wait), 90))


def _adept_log(message: str) -> None:
    try:
        with open(APP_DIR / "adept_debug.log", "a", encoding="utf-8") as handle:
            handle.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] {message}\n")
    except Exception:
        pass


class ponbClient(QObject):
    done = pyqtSignal(str, str, str)

    def __init__(self, settings=None):
        super().__init__(); self.voice_on = True
        self.settings = settings or {}
        self.page = ""

    def update_settings(self, settings):
        self.settings = settings

    def ask(self, prompt: str, page: str = ""):
        self.page = page or ""
        threading.Thread(target=self._run, args=(prompt,), daemon=True).start()

    def _run(self, prompt: str):
        reply, url = "", ""
        failed = False
        if (self.settings.get("qwen_api_key") or "").strip():
            try:
                reply = self._ask_qwen(prompt)
            except ponbRateLimit as limit:
                self.done.emit(f"⏳ Лимит бесплатной модели: жду {limit.wait} с и повторю…", "", "")
                time.sleep(limit.wait + 1)
                try:
                    reply = self._ask_qwen(prompt)
                except Exception as error:
                    _adept_log(f"retry failed: {error!r}")
                    reply = ""
                if not reply:
                    reply = ("Бесплатная модель сейчас занята: лимит — один ответ в 45 секунд. "
                             "Подожди минуту и спроси ещё раз.")
            except Exception as error:
                _adept_log(f"request failed: {error!r}")
                failed = True
                reply = ""
        if not reply:
            reply, url = think(prompt)
            if failed:
                reply = "⚠ Модель недоступна, отвечаю локально.\n" + reply
        try: wav = speak_to_file(reply) if self.voice_on else ""
        except Exception: wav = ""
        self.done.emit(reply, wav, url)

    def _ask_qwen(self, prompt: str) -> str:
        base = (self.settings.get("qwen_base") or
                "https://dashscope.aliyuncs.com/compatible-mode/v1").rstrip("/")
        model = self.settings.get("qwen_model") or "qwen-plus"
        system = ADEPT_SYSTEM_PROMPT.format(
            version=APP_VERSION, page=self.page or "стартовая страница")
        payload = json.dumps({
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.6,
        }).encode("utf-8")
        req = urllib.request.Request(
            base + "/chat/completions", data=payload,
            headers={"Content-Type": "application/json",
                     "Authorization": "Bearer " + self.settings.get("qwen_api_key", "").strip()})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            body = ""
            try:
                body = error.read().decode("utf-8", "ignore")
            except Exception:
                body = ""
            if error.code in (402, 429) or "FREE_LIMIT" in body:
                match = re.search(r"Retry after (\d+)", body)
                raise ponbRateLimit(int(match.group(1)) if match else 45)
            raise
        return (data.get("choices") or [{}])[0].get("message", {}).get("content", "").strip()


# ---------- ЗАСТАВКА ----------

SPLASH_HTML = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Ace Fox</title><style>'
 'html,body{margin:0;height:100%;background:#17181c}body{display:flex;align-items:center;justify-content:center;'
 "font-family:'Segoe UI',sans-serif;overflow:hidden}.box{text-align:center}.logo{width:110px;height:110px;"
 'margin:0 auto 26px;border-radius:50%;background:radial-gradient(circle at 32% 30%,#ff9440 0%,#ff7a1a 45%,#7c2d12 100%);'
 'display:flex;align-items:center;justify-content:center;font-size:56px;opacity:0;transform:scale(.6);'
 'box-shadow:0 0 38px rgba(255,122,26,.6);'
 'animation:pop 1s cubic-bezier(.2,.9,.3,1.2) forwards .2s}h1{color:#e8eaed;font-size:40px;letter-spacing:10px;'
 'margin:0;font-weight:600;opacity:0;animation:fade 1.2s ease forwards .9s}.sub{color:#9aa3b2;font-size:13px;'
 'margin-top:12px;letter-spacing:3px;opacity:0;animation:fade 1.2s ease forwards 1.5s}.line{width:0;height:2px;'
 'background:linear-gradient(90deg,transparent,#ff7a1a,transparent);margin:18px auto 0;animation:grow 1.4s ease forwards 1.3s}'
 '.ny{color:#ffcf3b;font-size:12px;letter-spacing:2px;margin-top:14px;opacity:0;animation:fade 1.2s ease forwards 1.7s}'
 '.flake{position:fixed;top:-8vh;color:#e8f4ff;opacity:.7;animation:fall linear infinite}'
 '@keyframes fall{to{transform:translateY(118vh) rotate(360deg)}}'
 '@keyframes pop{to{opacity:1;transform:scale(1)}}@keyframes fade{to{opacity:1}}@keyframes grow{to{width:260px}}'
 '</style></head><body><div class="box"><div class="logo">🦊</div><h1>ACE FOX</h1><div class="line"></div>'
 '<div class="sub">ЗАГРУЗКА…</div><div class="ny">🎄 С НОВЫМ ГОДОМ 🎄</div></div>'
 '<script>(function(){var f=["❄","❅","❆"];for(var i=0;i<26;i++){var d=document.createElement("span");'
 'd.className="flake";d.textContent=f[i%3];d.style.left=(Math.random()*100)+"%";'
 'd.style.fontSize=(8+Math.random()*12)+"px";d.style.animationDuration=(6+Math.random()*9)+"s";'
 'd.style.animationDelay=(-Math.random()*10)+"s";document.body.appendChild(d)}})();</script></body></html>')

def write_splash_page():
    SPLASH_HTML_FILE.write_text(SPLASH_HTML, encoding="utf-8")

class SplashWindow(QWidget):
    revealing = pyqtSignal(); finished = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(560, 430); self._anim = None
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0)
        self.view = QWebEngineView(); self.view.page().setBackgroundColor(QColor(0, 0, 0, 0))
        self.view.load(QUrl.fromLocalFile(str(SPLASH_HTML_FILE)))
        layout.addWidget(self.view); self.view.loadFinished.connect(self.on_loaded)

    def on_loaded(self, ok: bool):
        QTimer.singleShot(1400, self.fade_out)

    def fade_out(self):
        self.revealing.emit()
        anim = QPropertyAnimation(self, b"windowOpacity", self)
        anim.setDuration(800); anim.setStartValue(1.0); anim.setEndValue(0.0)
        anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        anim.finished.connect(self._done); self._anim = anim; anim.start()

    def _done(self):
        self.close(); self.finished.emit()

# ---------- СТАРТОВАЯ СТРАНИЦА ----------

START_HTML = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Ace Fox — старт</title>'
 '<script src="qrc:///qtwebchannel/qwebchannel.js"></script><style>'
 "body{font-family:'Segoe UI',sans-serif;margin:0;color:#e8eaed;min-height:100vh;display:flex;flex-direction:column;"
 'align-items:center;background:radial-gradient(1200px 600px at 50% -10%,#262a33 0%,#17181c 65%)}'
 '.logo{margin-top:64px;text-align:center}.logo h1{font-size:46px;color:#ff7a1a;margin:0;letter-spacing:3px}'
 '.logo p{color:#9aa3b2;margin:6px 0 0;font-size:14px}#searchbox{margin-top:30px;display:flex;gap:8px;width:min(600px,90vw)}'
 '#q{flex:1;background:#24262c;color:#e8eaed;border:1px solid #2f323a;border-radius:12px;padding:13px 18px;'
 'font-size:16px;outline:none;transition:border-color .15s}#q:focus{border-color:#ff7a1a}'
 '#go{background:#ff7a1a;color:#1c1917;border:none;border-radius:12px;padding:13px 22px;font-size:15px;'
 'font-weight:bold;cursor:pointer}#go:hover{background:#ff9440}#engines{margin-top:12px;display:flex;gap:6px}'
 '.eng{background:transparent;color:#9aa3b2;border:1px solid #2f323a;border-radius:9px;padding:6px 13px;'
 'cursor:pointer;font-size:13px}.eng:hover{color:#e8eaed;background:#22252c}'
 '.eng.sel{background:#ff7a1a;color:#1c1917;border-color:#ff7a1a;font-weight:bold}'
 "h2{font-size:12px;color:#6d7686;margin:34px 0 10px;letter-spacing:2px;text-transform:uppercase;"
 'border-bottom:1px solid #2a2d34;padding-bottom:6px}.grid,.fgrid{display:grid;grid-template-columns:repeat(4,132px);gap:10px}'
 '.tile{background:#1f2127;border:1px solid #2a2d34;border-radius:12px;padding:15px 8px;text-align:center;'
 'cursor:pointer;font-size:13px}.tile:hover{background:#26282f;border-color:#ff7a1a;transform:translateY(-2px)}'
 '.tile .em{font-size:24px;display:block;margin-bottom:6px}.fgrid{margin-bottom:44px}'
 '#snow{position:fixed;inset:0;pointer-events:none;z-index:0;overflow:hidden}'
 '#snow i{position:absolute;top:-10vh;color:#e8f4ff;opacity:.75;animation:fall linear infinite}'
 '@keyframes fall{to{transform:translateY(115vh) rotate(360deg)}}'
 '.lights{position:fixed;top:0;left:0;right:0;height:6px;z-index:2;pointer-events:none;'
 'background:repeating-linear-gradient(90deg,#ff3b3b 0 14px,#ffcf3b 14px 28px,#3bff7a 28px 42px,#3bc8ff 42px 56px,#c46bff 56px 70px);'
 'opacity:.85;box-shadow:0 0 14px rgba(255,207,59,.6)}'
 '.ny{margin-top:38px;padding:14px 22px;border-radius:14px;font-size:14px;color:#ffe9c7;'
 'background:rgba(255,122,26,.08);border:1px solid rgba(255,122,26,.35);text-align:center;'
 'box-shadow:0 10px 30px -18px rgba(255,122,26,.9)}'
 '.ny b{color:#ffcf3b}'
 '.logo h1,.logo p,#searchbox,#engines,h2,.grid,.fgrid{position:relative;z-index:1}'
  '.logo h1{position:relative}.logo h1::after{content:'';position:absolute;left:-4px;right:-4px;top:-2px;height:58%;pointer-events:none;background:linear-gradient(180deg,rgba(255,255,255,.92) 0%,rgba(232,244,255,.55) 45%,rgba(232,244,255,0) 100%);border-radius:14px;mix-blend-mode:screen;opacity:.85}h2{position:relative}h2::after{content:'';position:absolute;left:0;right:0;top:-5px;height:9px;pointer-events:none;border-radius:9px 9px 60% 60%/10px 10px 100% 100%;background:linear-gradient(180deg,#fff 0%,#e8f4ff 55%,rgba(232,244,255,0) 100%);box-shadow:0 2px 7px rgba(232,244,255,.35)}.tile{position:relative}.tile::before{content:'';position:absolute;left:-1px;right:-1px;top:-6px;height:11px;pointer-events:none;border-radius:11px 11px 55% 55%/12px 12px 100% 100%;background:linear-gradient(180deg,#fff 0%,#edf7ff 58%,rgba(237,247,255,0) 100%);box-shadow:0 3px 8px rgba(232,244,255,.3);opacity:.95}.ny{position:relative}.ny::before{content:'';position:absolute;left:-3px;right:-3px;top:-6px;height:10px;pointer-events:none;border-radius:10px 10px 60% 60%/12px 12px 100% 100%;background:linear-gradient(180deg,#fff 0%,#eaf6ff 60%,rgba(234,246,255,0) 100%);opacity:.9}.cat{position:fixed;right:26px;bottom:20px;z-index:3;pointer-events:none;display:flex;align-items:flex-end;gap:2px;filter:drop-shadow(0 8px 18px rgba(0,0,0,.45))}.cat svg{display:block;animation:breathe 3.6s ease-in-out infinite;transform-origin:50% 90%}@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.035)}}.zzz{position:relative;bottom:26px;font-size:13px;color:#dfe9f5;opacity:.75;letter-spacing:2px;animation:zzz 3.2s ease-in-out infinite}@keyframes zzz{0%{transform:translateY(0);opacity:.15}40%{opacity:.8}100%{transform:translateY(-14px);opacity:0}}'
 '.melt{position:absolute;left:2px;right:2px;top:-4px;height:0;pointer-events:none;border-radius:8px 8px 55% 55%/6px 6px 100% 100%;background:linear-gradient(180deg,#fff 0%,#eaf6ff 70%,rgba(234,246,255,.2) 100%);box-shadow:0 2px 6px rgba(232,244,255,.35);opacity:.95;z-index:2;transform-origin:50% 0;transition:height .35s ease}'
 '.tile.has-melt::before{display:none}'
 '.melt.drop{animation:snowdrop .55s ease-in forwards}'
 '@keyframes snowdrop{0%{transform:translateY(0) scaleY(1);opacity:.95}55%{transform:translateY(10px) scaleY(.9);opacity:.9}100%{transform:translateY(30px) scaleY(.25);opacity:0}}'
 '</style></head><body><div class="lights"></div><div id="snow"></div>'
 '<div class="logo"><h1>🦊 Ace Fox</h1><p>Поиск, который ты выбираешь сам</p></div>'
 '<div id="searchbox"><input id="q" placeholder="Что ищем?" onkeydown="if(event.key==\'Enter\')doSearch()">'
 '<button id="go" onclick="doSearch()">Найти</button></div>'
 '<div id="engines"><button class="eng sel" id="e-yandex" onclick="pickEngine(\'yandex\')">Яндекс</button>'
 "<button class='eng' id='e-google' onclick=\"pickEngine('google')\">Google</button>"
 "<button class='eng' id='e-bing' onclick=\"pickEngine('bing')\">Bing</button>"
 "<button class='eng' id='e-ddg' onclick=\"pickEngine('ddg')\">DuckDuckGo</button>"
 "<button class='eng' id='e-mail' onclick=\"pickEngine('mail')\">Mail.ru</button></div>"
 '<div class="ny">🎄 <b>С Новым годом!</b> Пусть год принесёт больше открытий — и ни одной ошибки на проде.</div>'
 '<h2>ДОМАШНИЕ СТРАНИЦЫ</h2><div class="grid" id="tiles"></div><h2>ФУНКЦИИ ACE FOX</h2><div class="fgrid">'
 "<div class='tile' onclick=\"fn('streams')\"><span class='em'>📺</span>Browstrim</div>"
 "<div class='tile' onclick=\"fn('vk')\"><span class='em'>💬</span>Мессенджер VK</div>"
 "<div class='tile' onclick=\"fn('account')\"><span class='em'>👤</span>Аккаунт VK ID</div>"
 "<div class='tile' onclick=\"fn('adept')\"><span class='em'>🤖</span>ponb</div>"
 "<div class='tile' onclick=\"fn('music')\"><span class='em'>🎵</span>Музыка</div>"
 "<div class='tile' onclick=\"fn('game')\"><span class='em'>⛏</span>Шахта</div>"
 "<div class='tile' onclick=\"fn('cloud')\"><span class='em'>☁</span>Облако</div>"
 "<div class='tile' onclick=\"fn('downloads')\"><span class='em'>📥</span>Загрузки</div>"
 "<div class='tile' onclick=\"fn('bookmarks')\"><span class='em'>📚</span>Закладки</div>"
 "<div class='tile' onclick=\"fn('history')\"><span class='em'>🕘</span>История</div>"
 "<div class='tile' onclick=\"fn('settings')\"><span class='em'>⚙</span>Настройки</div>"
 "<div class='tile' onclick=\"fn('extensions')\"><span class='em'>🧩</span>Расширения</div></div><script>"
 """(function(){var s=document.getElementById('snow');if(!s)return;var fl=['❄','❅','❆','•'];"""
 """for(var i=0;i<42;i++){var f=document.createElement('i');f.textContent=fl[i%4];"""
 """f.style.left=(Math.random()*100)+'%';f.style.fontSize=(8+Math.random()*14)+'px';"""
 """f.style.animationDuration=(6+Math.random()*10)+'s';f.style.animationDelay=(-Math.random()*12)+'s';"""
 """f.style.opacity=(0.25+Math.random()*0.5);s.appendChild(f)}})();"""
 "var bridge=null,engine='yandex';function pickEngine(e){engine=e;document.querySelectorAll('.eng').forEach("
 "function(b){b.classList.remove('sel')});document.getElementById('e-'+e).classList.add('sel')}"
 "var ENGINES={yandex:'https://yandex.ru/search/?text=',google:'https://www.google.com/search?q=',"
 "bing:'https://www.bing.com/search?q=',ddg:'https://duckduckgo.com/?q=',mail:'https://go.mail.ru/search?q='};"
 "function doSearch(){var t=document.getElementById('q').value.trim();if(t)bridge.open_url(ENGINES[engine]+"
 "encodeURIComponent(t))}function openSite(u){bridge.open_url(u)}function fn(n){bridge.open_function(n)}"
 "var TILES=[['🔗','VK','https://vk.com'],['▶','YouTube','https://www.youtube.com'],['📖','Википедия',"
 "'https://ru.wikipedia.org'],['🟡','Яндекс','https://ya.ru'],['🟠','Rutube','https://rutube.ru'],"
 "['✉','Mail.ru','https://mail.ru'],['🛒','Ozon','https://www.ozon.ru'],['🎮','Игры','https://store.steampowered.com']];"
 "function renderTiles(bm){var all=TILES.slice();bm.forEach(function(b){all.push(['🔖',b.title||b.url,b.url])});"
 "document.getElementById('tiles').innerHTML=all.map(function(t){return '<div class=\"tile\" onclick=\"openSite(\\''+"
 "t[2].replace(/'/g,'\\\\\\\\')+'\\')\"><span class=\"em\">'+t[0]+'</span>'+t[1]+'</div>'}).join('');initSnowCaps()}"
 "function initSnowCaps(){document.querySelectorAll('.tile,#go,.eng').forEach(function(el){if(el.querySelector('.melt'))return;if(getComputedStyle(el).position==='static')el.style.position='relative';var cap=document.createElement('span');cap.className='melt';el.appendChild(cap);el.classList.add('has-melt');var lvl=Math.random()*0.18;cap.style.height=Math.round(lvl*7)+'px';setInterval(function(){if(!cap.classList.contains('drop')){lvl=Math.min(1,lvl+0.025+Math.random()*0.02);cap.style.height=Math.round(lvl*7)+'px'}},400);el.addEventListener('mouseenter',function(){if(lvl<0.03)return;cap.classList.remove('drop');void cap.offsetWidth;cap.classList.add('drop');lvl=0;setTimeout(function(){cap.classList.remove('drop');cap.style.height='0px'},560)})})}initSnowCaps();"
 "new QWebChannel(qt.webChannelTransport,function(ch){bridge=ch.objects.startBridge;"
 "bridge.get_bookmarks().then(function(j){renderTiles(JSON.parse(j))})});</script><div class='cat' title='Котик спит'><svg width='132' height='84' viewBox='0 0 132 84' fill='none'><defs><linearGradient id='fur' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f6b26b'/><stop offset='1' stop-color='#d98a3e'/></linearGradient><linearGradient id='snowg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#ffffff'/><stop offset='1' stop-color='#dff0ff' stop-opacity='0.1'/></linearGradient></defs><ellipse cx='70' cy='62' rx='48' ry='17' fill='url(#fur)'/><ellipse cx='70' cy='62' rx='48' ry='17' fill='none' stroke='#b9742f' stroke-width='1.2' opacity='0.55'/><path d='M104 62c12 0 20-6 22-14' stroke='#d98a3e' stroke-width='9' stroke-linecap='round' fill='none'/><circle cx='38' cy='58' r='21' fill='url(#fur)'/><path d='M24 44l-3-12 12 6z' fill='#d98a3e' stroke='#b9742f' stroke-width='1' stroke-linejoin='round'/><path d='M50 42l4-12-12 5z' fill='#d98a3e' stroke='#b9742f' stroke-width='1' stroke-linejoin='round'/><path d='M28 58c3 2 6 2 9 0' stroke='#5b3a1e' stroke-width='1.8' stroke-linecap='round' fill='none'/><path d='M42 58c3 2 6 2 9 0' stroke='#5b3a1e' stroke-width='1.8' stroke-linecap='round' fill='none'/><path d='M38 64l2 2 2-2' stroke='#b9742f' stroke-width='1.6' stroke-linecap='round' fill='none'/><path d='M70 44c14 0 30 6 34 14' stroke='#d98a3e' stroke-width='10' stroke-linecap='round' fill='none'/><ellipse cx='70' cy='46' rx='34' ry='6' fill='url(#snowg)' opacity='0.9'/><ellipse cx='38' cy='38' rx='19' ry='4' fill='url(#snowg)' opacity='0.8'/></svg><span class='zzz'>z z z</span></div></body></html>")

def write_start_page():
    START_HTML_FILE.write_text(START_HTML, encoding="utf-8")

class StartBridge(QObject):
    def __init__(self, browser):
        super().__init__(); self.browser = browser

    @pyqtSlot(str)
    def open_url(self, url: str):
        self.browser.current_browser().load(QUrl(url))

    @pyqtSlot(result=str)
    def get_bookmarks(self):
        return json.dumps(self.browser.settings.get("bookmarks", []), ensure_ascii=False)

    @pyqtSlot(str)
    def open_function(self, name: str):
        b = self.browser
        actions = {"streams": b.toggle_streams_panel,
            "vk": b.toggle_vk_panel, "adept": b.toggle_adept_panel, "music": b.toggle_music_panel,
            "game": b.toggle_game_panel, "cloud": b.toggle_cloud_panel,
            "downloads": b.toggle_downloads_panel, "bookmarks": b.toggle_bookmarks_panel,
            "history": b.toggle_history_panel, "account": b.show_account,
            "settings": b.show_settings, "extensions": b.show_extensions}
        if name in actions: actions[name]()

# ---------- МУЗЫКА ----------

MUSIC_HTML = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Музыка Ace Fox</title>'
 '<script src="qrc:///qtwebchannel/qwebchannel.js"></script><style>'
 "body{font-family:'Segoe UI',sans-serif;margin:0;background:#1e1f24;color:#e8eaed}"
 'header{padding:10px 16px;background:#2a2b31}h1{font-size:18px;margin:0 0 4px;color:#ff7a1a}'
 '#services{display:flex;gap:8px;flex-wrap:wrap;margin-top:6px}'
 '.svc{background:#34363e;color:#e8eaed;border:none;border-radius:8px;padding:7px 13px;cursor:pointer;font-size:13px}'
 '.svc:hover{background:#44474f}main{display:flex;gap:12px;padding:12px;padding-bottom:70px}'
 'section{flex:1;background:#24262c;border-radius:8px;padding:10px;min-height:320px;max-height:55vh;overflow-y:auto}'
 'h2{font-size:14px;color:#9aa3b2;margin:4px 0 8px}.track{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:6px}'
 '.track:hover{background:#2e3138}.track button{background:#34363e;color:#e8eaed;border:none;border-radius:5px;padding:3px 9px;cursor:pointer;font-size:13px}'
 '.track button:hover{background:#44474f}.track .title{flex:1;font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
 'footer{position:fixed;bottom:0;left:0;right:0;background:#2a2b31;padding:8px 12px;display:flex;gap:10px;align-items:center}'
 '#player{flex:1}#now{font-size:12px;color:#ffd580;max-width:240px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
 '.empty{color:#9aa3b2;font-size:12px;padding:10px}'
 '</style></head><body><header><h1>🎵 Музыка Ace Fox</h1>'
 '<div style="font-size:12px;color:#9aa3b2">Официальные плееры — открываются новой вкладкой:</div><div id="services">'
 "<button class='svc' onclick=\"svc('https://music.yandex.ru')\">🟡 Яндекс Музыка</button>"
 "<button class='svc' onclick=\"svc('https://vk.com/audio')\">🔵 VK Музыка</button>"
 "<button class='svc' onclick=\"svc('https://rutube.ru/music/')\">🟠 Rutube Музыка</button>"
 "<button class='svc' onclick=\"svc('https://my.mail.ru/music')\">✉️ Mail.ru Музыка</button>"
 "<button class='svc' onclick=\"svc('https://open.spotify.com')\">🟢 Spotify</button></div></header>"
 '<main><section><h2>Архив (папка music рядом с browser.py)</h2><div id="tracks"></div></section>'
 '<section><h2>Плейлист профиля</h2><div id="playlist"></div></section></main>'
 '<footer><div id="now"></div><audio id="player" controls></audio></footer><script>'
 "var bridge=null,tracks=[],playlist=[];"
 "function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
 "function svc(u){bridge.open_service(u)}"
 "function render(){var t=document.getElementById('tracks');if(!tracks.length)t.innerHTML="
 "'<div class=\"empty\">Архив пуст. Положи свои .mp3 или .wav в папку «music» рядом с browser.py и переоткрой панель.</div>';"
 "else t.innerHTML=tracks.map(function(tr,i){return '<div class=\"track\"><button onclick=\"playTrack('+i+')\">▶</button>"
 "'+'<span class=\"title\">'+esc(tr.title)+'</span><button onclick=\"addTrack('+i+')\">➕</button></div>'}).join('');"
 "var p=document.getElementById('playlist');if(!playlist.length)p.innerHTML="
 "'<div class=\"empty\">Плейлист пуст. Жми «➕» у трека из архива.</div>';"
 "else p.innerHTML=playlist.map(function(tr,i){return '<div class=\"track\"><button onclick=\"playPlaylist('+i+')\">▶</button>"
 "'+'<span class=\"title\">'+esc(tr.title)+'</span><button onclick=\"removeTrack('+i+')\">✕</button></div>'}).join('')}"
 "function playSrc(u,ti){var a=document.getElementById('player');a.src=u;a.play();"
 "document.getElementById('now').textContent='▶ '+ti}"
 "function playTrack(i){playSrc(tracks[i].url,tracks[i].title)}"
 "function playPlaylist(i){playSrc(playlist[i].url,playlist[i].title)}"
 "function addTrack(i){bridge.add_to_playlist(tracks[i].url,tracks[i].title).then(refresh)}"
 "function removeTrack(i){bridge.remove_from_playlist(playlist[i].url).then(refresh)}"
 "function refresh(){bridge.get_tracks().then(function(j){tracks=JSON.parse(j);render()});"
 "bridge.get_playlist().then(function(j){playlist=JSON.parse(j);render()})}"
 "new QWebChannel(qt.webChannelTransport,function(ch){bridge=ch.objects.musicBridge;refresh()});"
 '</script></body></html>')

def write_music_page():
    MUSIC_HTML_FILE.write_text(MUSIC_HTML, encoding="utf-8")

class MusicBridge(QObject):
    def __init__(self, browser):
        super().__init__(); self.browser = browser

    @pyqtSlot(result=str)
    def get_tracks(self):
        tracks = []
        if MUSIC_DIR.exists():
            for f in sorted(list(MUSIC_DIR.glob("*.mp3")) + list(MUSIC_DIR.glob("*.wav"))):
                tracks.append({"title": f.stem, "url": QUrl.fromLocalFile(str(f)).toString()})
        return json.dumps(tracks, ensure_ascii=False)

    @pyqtSlot(result=str)
    def get_playlist(self):
        return json.dumps(self.browser.settings.get("playlist", []), ensure_ascii=False)

    @pyqtSlot(str, str, result=str)
    def add_to_playlist(self, url: str, title: str):
        pl = self.browser.settings.setdefault("playlist", [])
        if not any(t.get("url") == url for t in pl):
            pl.append({"url": url, "title": title}); save_settings(self.browser.settings); return "ok"
        return "exists"

    @pyqtSlot(str, result=str)
    def remove_from_playlist(self, url: str):
        s = self.browser.settings
        s["playlist"] = [t for t in s.get("playlist", []) if t.get("url") != url]
        save_settings(s); return "ok"

    @pyqtSlot(str)
    def open_service(self, url: str):
        self.browser.add_new_tab(url)

# ---------- ОБЛАКО ----------

CLOUD_HTML = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Облако Ace Fox</title>'
 '<script src="qrc:///qtwebchannel/qwebchannel.js"></script><style>'
 "body{font-family:'Segoe UI',sans-serif;margin:0;background:#1e1f24;color:#e8eaed}"
 'header{padding:12px 16px;background:#2a2b31}h1{font-size:18px;margin:0 0 4px;color:#3fd0ff}'
 '.sub{font-size:12px;color:#9aa3b2}main{padding:12px}'
 '#stats{background:#24262c;border-radius:8px;padding:10px 14px;font-size:13px;margin-bottom:12px}#stats b{color:#3fd0ff}'
 '.file{display:flex;align-items:center;gap:10px;padding:8px 10px;background:#24262c;border-radius:8px;margin-bottom:6px}'
 '.file .name{flex:1;font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}'
 '.file .size{font-size:12px;color:#9aa3b2;white-space:nowrap}.file .save{font-size:12px;color:#6ee787;white-space:nowrap}'
 '.file button{background:#34363e;color:#e8eaed;border:none;border-radius:5px;padding:4px 10px;cursor:pointer;font-size:12px}'
 '.file button:hover{background:#44474f}.empty{color:#9aa3b2;font-size:13px;padding:14px}'
 '.btn{background:#3fd0ff;color:#12212b;border:none;border-radius:8px;padding:8px 16px;font-weight:bold;cursor:pointer;margin-bottom:12px}'
 '.btn:hover{background:#6ee0ff}'
 '</style></head><body><header><h1>☁ Облако Ace Fox</h1><div class="sub">Файлы сжимаются локально — любые форматы. '
 'Возврат — байт в байт.</div></header><main><button class="btn" onclick="addFiles()">📂 Добавить файлы в облако</button>'
 '<div id="stats"></div><div id="list"></div></main><script>'
 "var bridge=null;function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
 "function fmt(n){if(n>=1073741824)return(n/1073741824).toFixed(2)+' ГБ';if(n>=1048576)return(n/1048576).toFixed(1)+' МБ';"
 "if(n>=1024)return(n/1024).toFixed(0)+' КБ';return n+' Б'}"
 "function refresh(){bridge.get_files().then(function(j){var files=JSON.parse(j),to=0,tp=0;"
 "files.forEach(function(f){to+=f.orig;tp+=f.packed});var st=document.getElementById('stats');"
 "if(files.length)st.innerHTML='Файлов: <b>'+files.length+'</b> — занято: <b>'+fmt(tp)+'</b> вместо '+fmt(to)+"
 "' — сэкономлено <b>'+Math.round((1-tp/to)*100)+'%</b>';else st.innerHTML='Облако пусто';"
 "var l=document.getElementById('list');if(!files.length)l.innerHTML="
 "'<div class=\"empty\">Перенеси файлы кнопкой «Добавить» — они сожмутся и останутся доступны для возврата.</div>';"
 "else l.innerHTML=files.map(function(f){var pct=f.orig?Math.round((1-f.packed/f.orig)*100):0;"
 "return '<div class=\"file\"><span class=\"name\">📄 '+esc(f.name)+'</span><span class=\"size\">'+fmt(f.orig)+' → '+"
 "fmt(f.packed)+'</span><span class=\"save\">-'+pct+'%</span><button onclick=\"restore(\\''+"
 "encodeURIComponent(f.name)+'\\')\">📥 Вернуть</button><button onclick=\"delFile(\\''+"
 "encodeURIComponent(f.name)+'\\')\">🗑</button></div>' '.file but}).join('')})}"
 "function addFiles(){bridge.add_files().then(refresh)}"
 "function restore(e){bridge.restore(decodeURIComponent(e)).then(refresh)}"
 "function delFile(e){bridge.delete_file(decodeURIComponent(e)).then(refresh)}"
 "new QWebChannel(qt.webChannelTransport,function(ch){bridge=ch.objects.cloudBridge;refresh()});"
 '</script></body></html>')

def write_cloud_page():
    CLOUD_HTML_FILE.write_text(CLOUD_HTML, encoding="utf-8")

class CloudBridge(QObject):
    def __init__(self, browser):
        super().__init__(); self.browser = browser

    def _load_meta(self) -> list:
        try: return json.loads(CLOUD_META_FILE.read_text(encoding="utf-8"))
        except Exception: return []

    def _save_meta(self, meta: list):
        CLOUD_META_FILE.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    @pyqtSlot(result=str)
    def get_files(self):
        return json.dumps(self._load_meta(), ensure_ascii=False)

    @pyqtSlot(result=str)
    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(self.browser, "Что переносим в облако?")
        if not paths: return "ok"
        added = 0; meta = self._load_meta()
        for p in paths:
            src = Path(p)
            if not src.is_file() or src.suffix == ".fox" or any(m["name"] == src.name for m in meta):
                continue
            dest = CLOUD_DIR / (src.name + ".fox")
            try:
                with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
                    z.write(src, arcname=src.name)
                orig, packed = src.stat().st_size, dest.stat().st_size
                note = "" if orig == 0 or packed/orig < .95 else " (уже сжат форматом)"
                meta.append({"name": src.name+note, "orig": orig, "packed": packed,
                             "date": datetime.datetime.now().strftime("%d.%m.%Y %H:%M")})
                added += 1
            except Exception as e:
                print("Облако: не удалось сжать", src.name, e)
        self._save_meta(meta); return f"ok:{added}"

    @pyqtSlot(str, result=str)
    def restore(self, name: str):
        zip_path = CLOUD_DIR / (name + ".fox")
        if not zip_path.exists(): return "нет архива"
        try:
            with zipfile.ZipFile(zip_path) as z: z.extractall(Path.home()/"Downloads")
            self.browser.statusBar().showMessage(f"☁ {name} возвращён в «Загрузки» нетронутым", 4000)
            return "ok"
        except Exception as e: return f"ошибка: {e}"

    @pyqtSlot(str, result=str)
    def delete_file(self, name: str):
        zip_path = CLOUD_DIR / (name + ".fox")
        self._save_meta([m for m in self._load_meta() if m["name"] != name])
        try:
            if zip_path.exists(): zip_path.unlink()
            return "ok"
        except Exception as e: return f"ошибка: {e}"

# ---------- BROWSTRIM ----------

STREAM_INDEX_PAGE = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Browstrim — в эфире</title>'
 "<style>body{font-family:'Segoe UI',sans-serif;margin:0;background:#17181c;color:#e8eaed}"
 'header{padding:14px 20px;background:#1f2127;border-bottom:1px solid #2a2d34}h1{font-size:22px;margin:0;color:#e0405c}'
 '.sub{font-size:12px;color:#9aa3b2;margin-top:3px}main{max-width:720px;margin:20px auto}'
 '.live{display:block;background:#1f2127;border:1px solid #2a2d34;border-radius:12px;padding:14px 18px;'
 'margin-bottom:10px;color:#e8eaed;text-decoration:none;font-size:15px}.live:hover{border-color:#e0405c}'
 '.live small{color:#9aa3b2;margin-left:8px}.empty{color:#9aa3b2;font-size:14px;padding:20px;text-align:center}'
 '</style></head><body><header><h1>🔴 Browstrim</h1><div class="sub">Стриминговая платформа Ace Fox</div></header>'
 '<main>STREAM_ROWS</main></body></html>')

STREAM_WATCH_PAGE = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Browstrim: STREAM_NAME</title>'
 "<style>body{font-family:'Segoe UI',sans-serif;margin:0;background:#17181c;color:#e8eaed}"
 'header{padding:10px 16px;background:#1f2127;border-bottom:1px solid #2a2d34}h1{font-size:18px;margin:0}'
 'h1 .dot{color:#e0405c}main{display:flex;gap:12px;padding:12px}#video{flex:3}'
 '#video img{width:100%;background:#000;border-radius:12px;display:block}'
 '#chat{flex:1;background:#1f2127;border-radius:12px;padding:10px;display:flex;flex-direction:column;max-height:80vh}'
 '#msgs{flex:1;overflow-y:auto;font-size:13px}#msgs div{padding:3px 0}#msgs b{color:#ff9a5c}'
 '#row{display:flex;gap:6px;margin-top:8px}#nick,#text{background:#24262c;color:#e8eaed;border:1px solid #2f323a;'
 'border-radius:7px;padding:6px 9px;font-size:13px}#nick{width:90px}#text{flex:1}'
 '#send{background:#e0405c;color:#fff;border:none;border-radius:7px;padding:6px 12px;cursor:pointer;font-weight:bold}'
 '</style></head><body><header><h1><span class="dot">● В ЭФИРЕ</span> STREAM_NAME</h1></header>'
 '<main><div id="video"><img src="/stream/STREAM_NAME" alt="стрим"></div><div id="chat"><div id="msgs"></div>'
 '<div id="row"><input id="nick" placeholder="Ник"><input id="text" placeholder="Сообщение…">'
 '<button id="send">➤</button></div></div></main><script>var NAME="STREAM_NAME";'
 "function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
 "function pollChat(){fetch('/chat/'+encodeURIComponent(NAME)).then(r=>r.json()).then(list=>{"
 "var m=document.getElementById('msgs');m.innerHTML=list.map(c=>'<div><b>'+esc(c.name)+':</b> '+esc(c.text)+'</div>').join('');"
 "m.scrollTop=m.scrollHeight})}"
 "document.getElementById('send').onclick=function(){var t=document.getElementById('text').value.trim();"
 "var n=document.getElementById('nick').value.trim()||'Гость';if(!t)return;"
 "fetch('/chat/'+encodeURIComponent(NAME),{method:'POST',headers:{'Content-Type':'application/json'},"
 "body:JSON.stringify({name:n,text:t})}).then(()=>{document.getElementById('text').value='';pollChat()})};"
 'pollChat();setInterval(pollChat,2500);</script></body></html>')

STREAM_PANEL_HTML = ('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Browstrim</title>'
 '<script src="qrc:///qtwebchannel/qwebchannel.js"></script><style>'
 "body{font-family:'Segoe UI',sans-serif;margin:0;background:#17181c;color:#e8eaed}"
 'header{padding:12px 16px;background:#1f2127;border-bottom:1px solid #2a2d34}h1{font-size:18px;margin:0;color:#e0405c}'
 '.sub{font-size:12px;color:#9aa3b2;margin-top:3px}main{padding:12px}#go{display:flex;gap:8px;margin-bottom:10px}'
 '#name{flex:1;background:#24262c;color:#e8eaed;border:1px solid #2f323a;border-radius:9px;padding:9px 12px;'
 'font-size:14px;outline:none}#name:focus{border-color:#e0405c}'
 '.btn{background:#e0405c;color:#fff;border:none;border-radius:9px;padding:9px 16px;font-weight:bold;cursor:pointer;font-size:14px}'
 '.btn:hover{background:#f0556f}.btn.stop{background:#3a3d45}#status{font-size:13px;margin-bottom:14px;color:#6ee787;min-height:18px}'
 "h2{font-size:12px;color:#6d7686;letter-spacing:2px;text-transform:uppercase;border-bottom:1px solid #2a2d34;padding-bottom:6px;margin:8px 0}"
 '.live{display:flex;align-items:center;gap:10px;background:#1f2127;border:1px solid #2a2d34;border-radius:10px;'
 'padding:10px 14px;margin-bottom:6px;font-size:14px}.live b{flex:1}.live small{color:#9aa3b2}'
 '.live button{background:#2a2d34;color:#e8eaed;border:none;border-radius:7px;padding:6px 12px;cursor:pointer;font-size:13px}'
 '.live button:hover{background:#3a3d45}.empty{color:#9aa3b2;font-size:13px;padding:10px}'
 '</style></head><body><header><h1>📺 Browstrim</h1><div class="sub">Свой стриминг Ace Fox — эфир видят все в твоей Wi-Fi сети</div></header>'
 '<main><div id="go"><input id="name" placeholder="Название твоего стрима" maxlength="30">'
 '<button class="btn" onclick="startStream()">● В эфир</button>'
 '<button class="btn stop" onclick="stopStream()">■ Стоп</button></div><div id="status"></div>'
 '<h2>Сейчас в эфире</h2><div id="list"></div></main><script>'
 "var bridge=null;function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}"
 "function render(list){var l=document.getElementById('list');if(!list.length)l.innerHTML="
 "'<div class=\"empty\">Пока никто не стримит. Будь первым — введи название и жми «● В эфир».</div>';"
 "else l.innerHTML=list.map(function(s){return '<div class=\"live\"><b>🔴 '+esc(s.name)+'</b><small>'+"
 "s.viewers+' смотрят</small><button onclick=\"watch(\\''+encodeURIComponent(s.name)+'\\')\">Смотреть</button></div>'}).join('')}"
 "function refresh(){bridge.get_streams().then(function(j){render(JSON.parse(j))})}"
 "function startStream(){var n=document.getElementById('name').value.trim();"
 "if(!n){document.getElementById('status').textContent='Придумай название стрима!';return}"
 "bridge.start_stream(n).then(function(res){document.getElementById('status').textContent="
 "res==='ok'?'● Ты в эфире! Экран транслируется.':(res==='busy'?'Уже идёт стрим — сначала «■ Стоп».':'Ошибка: '+res);refresh()})}"
 "function stopStream(){bridge.stop_stream().then(function(res){"
 "document.getElementById('status').textContent=res==='ok'?'Эфир завершён.':'';refresh()})}"
 "function watch(e){bridge.open_watch(decodeURIComponent(e))}"
 "new QWebChannel(qt.webChannelTransport,function(ch){bridge=ch.objects.streamsBridge;refresh();setInterval(refresh,3000)});"
 '</script></body></html>')

def write_browstrim_page():
    STREAM_HTML_FILE.write_text(STREAM_PANEL_HTML, encoding="utf-8")

class _StreamHandler(BaseHTTPRequestHandler):
    server_version = "Browstrim/1.0"

    def log_message(self, *args): pass

    def _send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        srv = self.server.app; path = urllib.parse.urlparse(self.path).path
        if path == "/":
            self._send(200, srv.index_page().encode("utf-8"), "text/html; charset=utf-8")
        elif path.startswith("/watch/"):
            page = STREAM_WATCH_PAGE.replace("STREAM_NAME", urllib.parse.unquote(path[7:]))
            self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
        elif path.startswith("/stream/"):
            self._mjpeg(urllib.parse.unquote(path[8:]))
        elif path.startswith("/chat/"):
            name = urllib.parse.unquote(path[6:])
            self._send(200, json.dumps(srv.get_chat(name), ensure_ascii=False).encode("utf-8"),
                       "application/json; charset=utf-8")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        srv = self.server.app; parsed = urllib.parse.urlparse(self.path)
        if parsed.path.startswith("/publish/"):
            name = urllib.parse.unquote(parsed.path[9:])
            length = int(self.headers.get("Content-Length", 0) or 0)
            srv.publish(name, self.rfile.read(length), "end=1" in (parsed.query or ""))
            self._send(200, b"ok", "text/plain")
        elif parsed.path.startswith("/chat/"):
            name = urllib.parse.unquote(parsed.path[6:])
            try:
                length = int(self.headers.get("Content-Length", 0) or 0)
                msg = json.loads(self.rfile.read(length) or b"{}")
                srv.add_chat_message(name, str(msg.get("name", "Гость"))[:24], str(msg.get("text", ""))[:300])
            except Exception: pass
            self._send(200, b"ok", "text/plain")
        else:
            self._send(404, b"not found", "text/plain")

    def _mjpeg(self, name):
        if not self.server.app.enter_stream(name):
            self._send(404, b"no stream", "text/plain"); return
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=foxframe")
        self.end_headers()
        try:
            while True:
                frame = self.server.app.get_frame(name)
                if frame is None: break
                self.wfile.write(b"--foxframe\r\nContent-Type: image/jpeg\r\nContent-Length: "
                                 + str(len(frame)).encode() + b"\r\n\r\n" + frame + b"\r\n")
                self.wfile.flush(); time.sleep(0.1)
        except Exception: pass
        finally: self.server.app.leave_stream(name)

class StreamServer:
    def __init__(self, port: int):
        self.channels = {}; self.lock = threading.Lock()
        self.httpd = ThreadingHTTPServer(("0.0.0.0", port), _StreamHandler)
        self.httpd.app = self
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def publish(self, name: str, data: bytes, ended: bool = False):
        with self.lock:
            if ended: self.channels.pop(name, None); return
            ch = self.channels.setdefault(name, {"viewers": 0, "chat": []}); ch["jpeg"] = data

    def get_frame(self, name: str):
        with self.lock:
            ch = self.channels.get(name); return ch.get("jpeg") if ch else None

    def enter_stream(self, name: str) -> bool:
        with self.lock:
            if name not in self.channels: return False
            self.channels[name]["viewers"] += 1; return True

    def leave_stream(self, name: str):
        with self.lock:
            if name in self.channels:
                self.channels[name]["viewers"] = max(0, self.channels[name]["viewers"]-1)

    def add_chat_message(self, name: str, nick: str, text: str):
        text = text.strip()
        if not text: return
        with self.lock:
            ch = self.channels.get(name)
            if ch is None: return
            ch["chat"].append({"name": nick, "text": text,
                               "time": datetime.datetime.now().strftime("%H:%M")})
            ch["chat"] = ch["chat"][-200:]

    def get_chat(self, name: str) -> list:
        with self.lock:
            ch = self.channels.get(name); return list(ch.get("chat", [])) if ch else []

    def index_page(self) -> str:
        rows = ""
        with self.lock: items = [(n, ch["viewers"]) for n, ch in self.channels.items()]
        for name, viewers in items:
            rows += (f'<a class="live" href="/watch/{urllib.parse.quote(name)}">'
                     f'🔴 {name}<small>{viewers} смотрят</small></a>')
        if not rows: rows = '<div class="empty">Эфиров нет. Запусти свой из панели 📺.</div>'
        return STREAM_INDEX_PAGE.replace("STREAM_ROWS", rows)

    def list_streams(self) -> list:
        with self.lock:
            return [{"name": n, "viewers": ch["viewers"]} for n, ch in self.channels.items()]

class ScreenBroadcaster(QObject):
    def __init__(self, name: str, port: int):
        super().__init__(); self.name = name; self.base = f"http://127.0.0.1:{port}"
        self.timer = QTimer(self); self.timer.timeout.connect(self._push); self.error = None

    def start(self, fps: int = 10):
        try:
            urllib.request.urlopen(f"{self.base}/publish/{urllib.parse.quote(self.name)}",
                                   data=b"HELLO", timeout=5)
        except Exception as e:
            self.error = str(e); return
        self.timer.start(max(50, int(1000/fps)))

    def stop(self):
        self.timer.stop()
        try:
            urllib.request.urlopen(f"{self.base}/publish/{urllib.parse.quote(self.name)}?end=1",
                                   data=b"BYE", timeout=5)
        except Exception: pass

    def _push(self):
        screen = QApplication.primaryScreen()
        if screen is None: return
        pm = screen.grabWindow(0)
        if pm.width() > 1280: pm = pm.scaledToWidth(1280, Qt.TransformationMode.SmoothTransformation)
        buf = QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly)
        pm.save(buf, "JPEG", 70)
        try:
            req = urllib.request.Request(f"{self.base}/publish/{urllib.parse.quote(self.name)}",
                                         data=bytes(buf.data()), method="POST")
            urllib.request.urlopen(req, timeout=5)
        except Exception: pass

class StreamsBridge(QObject):
    def __init__(self, browser):
        super().__init__(); self.browser = browser

    @pyqtSlot(result=str)
    def get_streams(self):
        if self.browser.stream_server is None: return "[]"
        return json.dumps(self.browser.stream_server.list_streams(), ensure_ascii=False)

    @pyqtSlot(str, result=str)
    def start_stream(self, name: str):
        name = name.strip()
        if not re.fullmatch(r"[A-Za-zА-Яа-яЁё0-9_\- ]{2,30}", name):
            return "название: буквы, цифры, пробел, 2–30 символов"
        if self.browser.stream_server is None: return "сервер не запустился"
        if self.browser.broadcaster is not None: return "busy"
        b = ScreenBroadcaster(name, self.browser.stream_port); b.start()
        if b.error: return b.error
        self.browser.broadcaster = b; return "ok"

    @pyqtSlot(result=str)
    def stop_stream(self):
        if self.browser.broadcaster is None: return "нет эфира"
        self.browser.broadcaster.stop(); self.browser.broadcaster = None; return "ok"

    @pyqtSlot(str)
    def open_watch(self, name: str):
        if self.browser.stream_port is None: return
        self.browser.add_new_tab(f"http://127.0.0.1:{self.browser.stream_port}/watch/{urllib.parse.quote(name)}")

# ---------- ИКОНКА ----------

def make_ace_fox_icon(size: int = 256) -> QIcon:
    dirs = [RES_DIR]
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        dirs.append(Path(meipass))
    for folder in dirs:
        for name in ("fox_ny.ico", "fox.ico", "fox_ny.png"):
            ico_path = folder / name
            if ico_path.exists():
                icon = QIcon(str(ico_path))
                if not icon.isNull():
                    return icon
    pix = QPixmap(size, size); pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix); p.setRenderHint(QPainter.RenderHint.Antialiasing); s = size/256.0
    p.setPen(QPen(QColor("#1a3a6b"), 6*s)); p.setBrush(QBrush(QColor("#2b6fd4")))
    p.drawEllipse(QRectF(48*s, 48*s, 160*s, 160*s))
    p.setPen(QPen(QColor(255, 255, 255, 90), 3*s))
    p.drawEllipse(QRectF(88*s, 48*s, 80*s, 160*s))
    p.drawLine(QPointF(48*s, 128*s), QPointF(208*s, 128*s))
    p.setPen(QPen(QColor("#ff7a1a"), 26*s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    path = QPainterPath(); path.moveTo(200*s, 190*s)
    path.cubicTo(240*s, 130*s, 190*s, 60*s, 110*s, 64*s); p.drawPath(path)
    p.setPen(QPen(QColor("#ffffff"), 26*s, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    tail = QPainterPath(); tail.moveTo(112*s, 64*s)
    tail.cubicTo(96*s, 66*s, 88*s, 70*s, 82*s, 76*s); p.drawPath(tail)
    p.setPen(QPen(QColor("#c2410c"), 4*s)); p.setBrush(QBrush(QColor("#ff7a1a")))
    p.drawEllipse(QRectF(120*s, 96*s, 84*s, 74*s))
    p.drawPolygon(QPolygonF([QPointF(124*s, 104*s), QPointF(118*s, 66*s), QPointF(146*s, 90*s)]))
    p.drawPolygon(QPolygonF([QPointF(190*s, 96*s), QPointF(200*s, 60*s), QPointF(206*s, 100*s)]))
    p.setBrush(QBrush(QColor("#ffe3c2"))); p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QRectF(136*s, 132*s, 56*s, 44*s))
    p.setBrush(QBrush(QColor("#3b1f0b"))); p.drawEllipse(QRectF(158*s, 156*s, 12*s, 10*s))
    p.setBrush(QBrush(QColor("#1c1917")))
    p.drawEllipse(QRectF(140*s, 118*s, 10*s, 12*s)); p.drawEllipse(QRectF(178*s, 118*s, 10*s, 12*s))
    p.end(); return QIcon(pix)

class LinkTabView(QWebEngineView):
    def __init__(self, browser):
        super().__init__(); self.browser = browser

    def createWindow(self, wtype):
        return self.browser.add_new_tab("")

# ---------- ИГРА «ШАХТА» ----------

class DiamondGame(QWidget):
    COLS, ROWS, CELL = 14, 9, 44

    def __init__(self):
        super().__init__()
        self.setFixedSize(self.COLS*self.CELL, self.ROWS*self.CELL+70)
        self.reset()
        self.timer = QTimer(self); self.timer.timeout.connect(self.regain_energy)
        self.timer.start(2000)

    def reset(self):
        self.grid = [["rock"]*self.COLS for _ in range(self.ROWS)]
        total = self.COLS*self.ROWS
        spots = random.sample([(r, c) for r in range(self.ROWS) for c in range(self.COLS)], total//5)
        for i, (r, c) in enumerate(spots):
            self.grid[r][c] = "generator" if i % 2 == 0 else "diamond"
        self.revealed = set(); self.energy = 10; self.max_energy = 20
        self.score = 0; self.diamonds = 0; self.generators = 0
        self.status = "Копай! Генератор = +3 энергии, алмаз = +10 очков."
        self.update()

    def regain_energy(self):
        if self.energy < self.max_energy: self.energy += 1; self.update()

    def mousePressEvent(self, event):
        pos = event.position().toPoint()
        col, row = pos.x()//self.CELL, (pos.y()-70)//self.CELL
        if not (0 <= row < self.ROWS and 0 <= col < self.COLS): return
        if (row, col) in self.revealed: return
        if self.energy <= 0:
            self.status = "Энергия кончилась! Подожди — она копится сама (или найди генератор)."
            self.update(); return
        self.energy -= 1; self.revealed.add((row, col)); cell = self.grid[row][col]
        if cell == "generator":
            self.generators += 1; self.energy = min(self.max_energy, self.energy+3)
            self.status = f"⚡ Генератор! +3 энергии (всего найдено: {self.generators})"
        elif cell == "diamond":
            self.diamonds += 1; self.score += 10
            self.status = f"💎 Алмазная руда! +10 очков (алмазов: {self.diamonds}, счёт: {self.score})"
        else:
            left = self.COLS*self.ROWS - len(self.revealed)
            self.status = f"Камень… Осталось проверить клеток: {left}"
        if all(self.grid[r][c] != "diamond" or (r, c) in self.revealed
               for r in range(self.ROWS) for c in range(self.COLS)):
            self.status = f"🏆 Все алмазы найдены! Счёт: {self.score}"
        self.update()

    def paintEvent(self, event):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#1e1f24"))
        p.setPen(QColor("#e8eaed")); p.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        p.drawText(10, 20, f"⚡ Энергия: {self.energy}/{self.max_energy}    💎 Алмазы: "
                           f"{self.diamonds}    ⭐ Счёт: {self.score}")
        p.setFont(QFont("Segoe UI", 9)); p.setPen(QColor("#9aa3b2"))
        p.drawText(10, 40, self.status[:90])
        for r in range(self.ROWS):
            for c in range(self.COLS):
                x, y = c*self.CELL, 70+r*self.CELL
                rect = QRectF(x+2, y+2, self.CELL-4, self.CELL-4)
                if (r, c) in self.revealed:
                    cell = self.grid[r][c]
                    if cell == "generator": p.setBrush(QBrush(QColor("#ff9a1a"))); label = "⚡"
                    elif cell == "diamond": p.setBrush(QBrush(QColor("#3fd0ff"))); label = "◆"
                    else: p.setBrush(QBrush(QColor("#3a3d45"))); label = ""
                    p.setPen(QPen(QColor("#22242a"), 1))
                else:
                    p.setBrush(QBrush(QColor("#5d5346"))); p.setPen(QPen(QColor("#433c33"), 1)); label = ""
                p.drawRoundedRect(rect, 4, 4)
                if label:
                    p.setPen(QColor("#1c1917")); p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
                    p.drawText(rect, Qt.AlignmentFlag.AlignCenter, label)
        p.end()

class GamePanel(QWidget):
    def __init__(self):
        super().__init__(); layout = QVBoxLayout(self)
        self.game = DiamondGame()
        btn = QPushButton("🔄 Новая игра"); btn.clicked.connect(self.game.reset)
        layout.addWidget(self.game, alignment=Qt.AlignmentFlag.AlignCenter); layout.addWidget(btn)

# ---------- VK ID (официальный OAuth 2.1 + PKCE) ----------

VKID_BASE = "https://id.vk.ru"
VKID_SCOPE = "vkid.personal_info email"

def _b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

def vkid_pkce_pair():
    verifier = _b64url(os.urandom(50))
    challenge = _b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    return verifier, challenge

def vkid_authorize_url(client_id: str, redirect_uri: str, state: str, challenge: str) -> str:
    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "scope": VKID_SCOPE,
        "prompt": "login",
        "lang_id": "0",
    }
    return VKID_BASE + "/authorize?" + urllib.parse.urlencode(params)

def _vk_post(url: str, data: dict) -> dict:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/x-www-form-urlencoded", "User-Agent": "AceFox"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))

def vkid_exchange_code(client_id, redirect_uri, code, device_id, code_verifier, state):
    data = {
        "grant_type": "authorization_code",
        "code_verifier": code_verifier,
        "redirect_uri": redirect_uri,
        "code": code,
        "client_id": client_id,
        "device_id": device_id,
        "state": state,
    }
    tokens = _vk_post(VKID_BASE + "/oauth2/auth", data)
    if tokens.get("error"):
        raise RuntimeError(tokens.get("error_description") or tokens.get("error"))
    user = _vk_post(VKID_BASE + "/oauth2/user_info", {
        "client_id": client_id, "access_token": tokens.get("access_token", "")})
    if user.get("error"):
        raise RuntimeError(user.get("error_description") or user.get("error"))
    return tokens, (user.get("user") or {})

class AccountDialog(QDialog):
    vk_done = pyqtSignal(dict)
    vk_error = pyqtSignal(str)

    def __init__(self, browser):
        super().__init__(browser)
        self.browser = browser
        self.account = browser.account
        self.setWindowTitle("Аккаунт Ace Fox — VK ID")
        self.resize(560, 690)
        self.layout_box = QVBoxLayout(self)
        self._verifier = None; self._state = None
        self._redirect_uri = None; self._client_id = None
        self.vk_done.connect(self._on_vk_done)
        self.vk_error.connect(self._on_vk_error)
        self.view = None
        self._render()

    def _clear(self):
        while self.layout_box.count():
            item = self.layout_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def _render(self):
        self._clear()
        layout = self.layout_box
        if self.account:
            title = QLabel("👤 Вход через VK ID выполнен")
            title.setStyleSheet("font-size:16px;font-weight:600")
            layout.addWidget(title)
            avatar = self.account.get("avatar", "")
            if avatar:
                try:
                    req = urllib.request.Request(avatar, headers={"User-Agent": "AceFox"})
                    raw = urllib.request.urlopen(req, timeout=3).read()
                    pm = QPixmap(); pm.loadFromData(raw)
                    if not pm.isNull():
                        lbl = QLabel()
                        lbl.setPixmap(pm.scaled(96, 96, Qt.AspectRatioMode.KeepAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation))
                        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        layout.addWidget(lbl)
                except Exception:
                    pass
            layout.addWidget(QLabel(f"Имя: {self.account.get('name') or 'Пользователь VK ID'}"))
            if self.account.get("email"):
                layout.addWidget(QLabel(f"Email: {self.account['email']}"))
            if self.account.get("id"):
                layout.addWidget(QLabel(f"VK ID: {self.account['id']}"))
            if self.account.get("since"):
                layout.addWidget(QLabel(f"В Ace Fox с: {self.account['since']}"))
            layout.addWidget(QLabel("Все функции Ace Fox по-прежнему бесплатны."))
            b_out = QPushButton("Выйти из аккаунта")
            b_out.clicked.connect(self.logout)
            layout.addWidget(b_out)
            layout.addStretch(1)
            return
        s = self.browser.settings
        layout.addWidget(QLabel("Регистрация и вход в Ace Fox через официальный VK ID (OAuth 2.1 + PKCE)."))
        layout.addWidget(QLabel("1. Создай приложение в кабинете VK ID для бизнеса: https://id.vk.ru/ "
                                "(тип «Веб») и укажи доверенный Redirect URL:"))
        redirect = (s.get("vk_redirect_uri") or DEFAULT_VK_REDIRECT).strip()
        rid = QLabel(redirect)
        rid.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(rid)
        layout.addWidget(QLabel("2. Скопируй Client ID приложения и вставь сюда:"))
        self.client_edit = QLineEdit(s.get("vk_client_id", ""))
        self.client_edit.setPlaceholderText("Client ID из VK ID")
        layout.addWidget(self.client_edit)
        self.login_btn = QPushButton("Войти через VK ID")
        self.login_btn.clicked.connect(self.start_login)
        layout.addWidget(self.login_btn)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.view = QWebEngineView()
        self.view.setMinimumHeight(360)
        self.view.hide()
        layout.addWidget(self.view, stretch=1)
        if s.get("vk_client_id"):
            self.status.setText("Можно нажать «Войти через VK ID» — откроется форма VK ID.")

    def start_login(self):
        client_id = self.client_edit.text().strip()
        if not client_id:
            self.status.setText("Сначала укажи Client ID приложения VK ID.")
            return
        redirect = (self.browser.settings.get("vk_redirect_uri") or DEFAULT_VK_REDIRECT).strip()
        self.browser.settings["vk_client_id"] = client_id
        save_settings(self.browser.settings)
        self._client_id = client_id; self._redirect_uri = redirect
        self._verifier, challenge = vkid_pkce_pair()
        self._state = _b64url(os.urandom(32))
        url = vkid_authorize_url(client_id, redirect, self._state, challenge)
        self.login_btn.setEnabled(False)
        self.status.setText("Открываю VK ID… Войди в аккаунт и разреши доступ.")
        self.view.urlChanged.connect(self._on_vk_url)
        self.view.show()
        self.view.load(QUrl(url))

    def _on_vk_url(self, qurl):
        if not self._redirect_uri:
            return
        url = qurl.toString()
        if not url.startswith(self._redirect_uri):
            return
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        if not params and parsed.fragment:
            params = urllib.parse.parse_qs(parsed.fragment)
        err = (params.get("error") or [""])[0]
        if err:
            self._on_vk_error((params.get("error_description") or [err])[0])
            return
        code = (params.get("code") or [""])[0]
        state = (params.get("state") or [""])[0]
        device_id = (params.get("device_id") or [""])[0]
        if not code:
            self._on_vk_error("VK ID не вернул код подтверждения.")
            return
        if state != self._state:
            self._on_vk_error("Проверка state не пройдена — попробуй войти ещё раз.")
            return
        self.status.setText("Обмениваю код на токен…")
        args = (self._client_id, self._redirect_uri, code, device_id, self._verifier, state)
        threading.Thread(target=self._exchange_worker, args=args, daemon=True).start()

    def _exchange_worker(self, client_id, redirect_uri, code, device_id, verifier, state):
        try:
            tokens, info = vkid_exchange_code(client_id, redirect_uri, code, device_id, verifier, state)
            self.vk_done.emit({"tokens": tokens, "info": info, "device_id": device_id})
        except Exception as exc:
            self.vk_error.emit(str(exc))

    def _on_vk_done(self, data):
        tokens = data.get("tokens") or {}
        info = data.get("info") or {}
        first = str(info.get("first_name") or "").strip()
        last = str(info.get("last_name") or "").strip()
        name = (first + " " + last).strip() or "Пользователь VK ID"
        account = {
            "provider": "vk_id",
            "id": str(info.get("user_id") or tokens.get("user_id") or ""),
            "name": name,
            "avatar": str(info.get("avatar") or ""),
            "email": str(info.get("email") or ""),
            "since": datetime.date.today().isoformat(),
            "access_token": str(tokens.get("access_token") or ""),
            "refresh_token": str(tokens.get("refresh_token") or ""),
            "expires_at": int(time.time()) + int(tokens.get("expires_in") or 0),
            "device_id": str(data.get("device_id") or ""),
        }
        self.browser.account = account
        save_account(account)
        self.browser.refresh_account_status()
        self.account = account
        self._render()
        QMessageBox.information(self, "VK ID", f"Готово! Вы вошли как {name}.")

    def _on_vk_error(self, msg):
        self.status.setText(f"Ошибка VK ID: {msg}")
        if hasattr(self, "login_btn"):
            self.login_btn.setEnabled(True)

    def logout(self):
        acc = self.account or {}
        token = acc.get("access_token")
        client_id = self.browser.settings.get("vk_client_id") or self._client_id
        if token and client_id:
            try:
                _vk_post(VKID_BASE + "/oauth2/logout", {"client_id": client_id, "access_token": token})
            except Exception:
                pass
        self.browser.account = None
        try:
            if ACCOUNT_FILE.exists(): ACCOUNT_FILE.unlink()
        except OSError:
            pass
        self.browser.refresh_account_status()
        self.accept()

# ---------- ЛОКАЛЬНЫЙ ИИ (llama.cpp + Qwen2.5 3B) ----------

LOCAL_AI_DIR = Path(os.environ.get("LOCALAPPDATA") or str(Path.home())) / "AceFoxAI"
LOCAL_AI_LEGACY_DIR = Path.home() / "AceFoxAI"
LOCAL_AI_LLAMA_URL = ("https://github.com/ggml-org/llama.cpp/releases/download/b13327/"
                      "llama-b13327-bin-win-vulkan-x64.zip")
LOCAL_AI_MODEL_URL = ("https://huggingface.co/bartowski/Qwen2.5-3B-Instruct-GGUF/resolve/main/"
                      "Qwen2.5-3B-Instruct-Q4_K_M.gguf")
LOCAL_AI_MODEL_NAME = "Qwen2.5-3B-Instruct-Q4_K_M.gguf"
LOCAL_AI_BASE = "http://127.0.0.1:8080/v1"
PONB_MODEL_DIR = Path.home() / "ponb" / "models"
PONB_MODEL_NAME = "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"


def _local_ai_model_path():
    """Модель ponb, если установлена, иначе локальная Qwen2.5."""
    ponb_model = PONB_MODEL_DIR / PONB_MODEL_NAME
    if ponb_model.is_file():
        return ponb_model
    for folder in _local_ai_dirs():
        model = folder / "models" / LOCAL_AI_MODEL_NAME
        if model.is_file():
            return model
    return None


def _local_ai_dirs():
    return [LOCAL_AI_DIR, LOCAL_AI_LEGACY_DIR]


def local_ai_state():
    """(установлен, запущен, папка)"""
    installed, found = False, None
    for folder in _local_ai_dirs():
        if ((folder / "llama" / "llama-server.exe").is_file()
                and _local_ai_model_path() is not None):
            installed, found = True, folder
            break
    running = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2) as resp:
            running = resp.status == 200
    except Exception:
        running = False
    return installed, running, found


class LocalAIInstall:
    def __init__(self, target: Path, settings: dict, on_progress, on_done):
        self.target = target
        self.settings = settings
        self.on_progress = on_progress
        self.on_done = on_done

    def start(self):
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            self._install()
            self.on_done(True, "Локальный ИИ установлен, запущен и прописан в автозагрузку.")
        except Exception as error:
            self.on_done(False, str(error))

    def _install(self):
        target = self.target
        (target / "llama").mkdir(parents=True, exist_ok=True)
        (target / "models").mkdir(parents=True, exist_ok=True)
        llama_dir = target / "llama"
        exe = llama_dir / "llama-server.exe"
        model = _local_ai_model_path() or (target / "models" / LOCAL_AI_MODEL_NAME)

        if not exe.is_file():
            self.on_progress(1, "Скачиваю llama.cpp…")
            zip_path = target / "llama.zip"
            self._download_simple(LOCAL_AI_LLAMA_URL, zip_path, 1, 15, "Скачиваю llama.cpp…")
            self.on_progress(16, "Распаковываю llama.cpp…")
            with zipfile.ZipFile(zip_path) as archive:
                archive.extractall(llama_dir)
            try:
                zip_path.unlink()
            except Exception:
                pass
            if not exe.is_file():
                raise RuntimeError("llama-server.exe не найден после распаковки")

        if not model.is_file() or model.stat().st_size < 1_000_000_000:
            model = target / "models" / LOCAL_AI_MODEL_NAME
            self.on_progress(18, "Скачиваю модель Qwen 3B (~1,9 ГБ)…")
            self._download_parallel(LOCAL_AI_MODEL_URL, model, 18, 88)

        is_ponb = model == (PONB_MODEL_DIR / PONB_MODEL_NAME)
        ctx = "3072" if is_ponb else "4096"
        self.on_progress(90, "Запускаю локальный ИИ…")
        subprocess.Popen(
            [str(exe), "-m", str(model), "--host", "127.0.0.1", "--port", "8080",
             "-ngl", "99", "-c", ctx, "--alias", "local"],
            cwd=str(llama_dir), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

        ready = False
        for _ in range(45):
            time.sleep(2)
            try:
                with urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=2) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                pass
        if not ready:
            raise RuntimeError("llama-server не поднялся")

        self.on_progress(96, "Добавляю в автозагрузку…")
        startup = (Path(os.environ.get("APPDATA") or str(Path.home()))
                   / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup")
        startup.mkdir(parents=True, exist_ok=True)
        vbs = ('Set sh = CreateObject("WScript.Shell")\r\n'
               f'sh.Run """{exe}"" -m ""{model}"" --host 127.0.0.1 --port 8080 -ngl 99 -c {ctx} --alias local", 0, False')
        (startup / "AceFox-LocalAI.vbs").write_text(vbs, encoding="ascii", errors="ignore")

        self.settings["qwen_base"] = LOCAL_AI_BASE
        self.settings["qwen_model"] = "local"
        self.settings["qwen_api_key"] = "local"
        save_settings(self.settings)
        self.on_progress(100, "Готово")

    def _download_simple(self, url, dest, p0, p1, label):
        with urllib.request.urlopen(url, timeout=60) as resp:
            total = int(resp.headers.get("Content-Length") or 0)
            done = 0
            with open(dest, "wb") as handle:
                while True:
                    chunk = resp.read(1024 * 256)
                    if not chunk:
                        break
                    handle.write(chunk)
                    done += len(chunk)
                    if total:
                        self.on_progress(p0 + int((p1 - p0) * done / total), label)

    def _download_parallel(self, url, dest, p0, p1, parts=8):
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as resp:
            size = int(resp.headers.get("Content-Length") or 0)
        if size <= 0:
            self._download_simple(url, dest, p0, p1, "Скачиваю модель Qwen2.5 3B…")
            return
        chunk = (size + parts - 1) // parts
        tmp = dest.parent / (dest.name + ".parts")
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True, exist_ok=True)
        total_done = {"value": 0}
        lock = threading.Lock()
        errors = []

        def part(i):
            start = i * chunk
            end = min(size - 1, (i + 1) * chunk - 1)
            if start > end:
                return
            try:
                req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
                with urllib.request.urlopen(req, timeout=120) as resp, open(tmp / f"p{i}.bin", "wb") as handle:
                    while True:
                        chunk_data = resp.read(1024 * 256)
                        if not chunk_data:
                            break
                        handle.write(chunk_data)
                        with lock:
                            total_done["value"] += len(chunk_data)
                            self.on_progress(p0 + int((p1 - p0) * total_done["value"] / size),
                                             "Скачиваю модель Qwen2.5 3B…")
            except Exception as error:
                errors.append(error)

        threads = [threading.Thread(target=part, args=(i,))
                   for i in range(parts) if i * chunk <= size - 1]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        if errors:
            raise errors[0]
        with open(dest, "wb") as out:
            for i in range(parts):
                piece = tmp / f"p{i}.bin"
                if piece.is_file():
                    with open(piece, "rb") as handle:
                        shutil.copyfileobj(handle, out, 1024 * 1024)
        shutil.rmtree(tmp, ignore_errors=True)
        if dest.stat().st_size != size:
            raise RuntimeError("Размер скачанной модели не совпал")


def install_local_ai(parent):
    installed, running, found = local_ai_state()
    if running:
        QMessageBox.information(parent, "Локальный ИИ", "Локальный ИИ уже установлен и работает.")
        return
    target = found or LOCAL_AI_DIR
    answer = QMessageBox.question(
        parent, "Локальный ИИ",
        "Установить локальный ИИ (Qwen)?\n\n"
        "Скачается ~2 ГБ (llama.cpp и модель) в папку:\n"
        f"{target}\n\nРегистрация и ключи не нужны, лимитов нет.")
    if answer != QMessageBox.StandardButton.Yes:
        return
    prog = QProgressDialog("Подготовка…", "", 0, 100, parent)
    prog.setWindowTitle("Установка локального ИИ")
    prog.setWindowModality(Qt.WindowModality.ApplicationModal)
    prog.setMinimumDuration(0)
    prog.setCancelButton(None)
    prog.show()

    def on_progress(value, text):
        prog.setValue(value)
        prog.setLabelText(text)

    def on_done(ok, message):
        prog.close()
        if ok:
            parent.adept.update_settings(parent.settings)
            refresh = getattr(parent, "_refresh_ai_button", None)
            if refresh:
                refresh()
            QMessageBox.information(parent, "Локальный ИИ",
                                    message + "\nponb уже переключён на локальную модель.")
        else:
            QMessageBox.warning(parent, "Локальный ИИ", "Не удалось установить: " + message)

    worker = LocalAIInstall(target, parent.settings, on_progress, on_done)
    parent._local_ai_install = worker
    worker.start()


# ---------- НАСТРОЙКИ ----------

class SettingsDialog(QDialog):
    def __init__(self, browser):
        super().__init__(browser); self.browser = browser
        self.setWindowTitle("Настройки Ace Fox"); self.resize(500, 720)
        s = browser.settings; layout = QVBoxLayout(self)
        self.cb_dark = QCheckBox("Тёмная тема браузера"); self.cb_dark.setChecked(s["dark_theme"])
        self.cb_adblock = QCheckBox("Блокировщик рекламы"); self.cb_adblock.setChecked(s["adblock"])
        self.cb_scripts = QCheckBox("Пользовательские скрипты (расширения)")
        self.cb_scripts.setChecked(s["userscripts"])
        self.cb_voice = QCheckBox("Голос ассистента ponb"); self.cb_voice.setChecked(s["voice"])
        self.cb_history = QCheckBox("Сохранять историю посещений")
        self.cb_history.setChecked(s.get("history", True))
        self.cb_tray = QCheckBox("Сворачивать в трей при закрытии")
        self.cb_tray.setChecked(s.get("tray", True))
        for cb in (self.cb_dark, self.cb_adblock, self.cb_scripts, self.cb_voice, self.cb_history, self.cb_tray):
            layout.addWidget(cb)
        layout.addWidget(QLabel("Домашняя страница (start = стартовая страница Ace Fox):"))
        self.home_edit = QLineEdit(s["home_page"]); layout.addWidget(self.home_edit)
        layout.addWidget(QLabel("ponb · ключ Qwen (DashScope API):"))
        self.qwen_key = QLineEdit(s.get("qwen_api_key", ""))
        self.qwen_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.qwen_key.setPlaceholderText("sk-…")
        layout.addWidget(self.qwen_key)
        layout.addWidget(QLabel("ponb · модель Qwen:"))
        self.qwen_model = QLineEdit(s.get("qwen_model", "qwen-plus") or "qwen-plus")
        layout.addWidget(self.qwen_model)
        layout.addWidget(QLabel("ponb · локальный ИИ (Qwen, без регистрации и лимитов):"))
        _, running, _ = local_ai_state()
        self.ai_status = QLabel("Статус: " + ("работает" if running else "не установлен"))
        layout.addWidget(self.ai_status)
        self.ai_btn = QPushButton("Установить локальный ИИ (~2 ГБ)")
        self.ai_btn.clicked.connect(lambda: install_local_ai(self))
        layout.addWidget(self.ai_btn)
        layout.addWidget(QLabel("VK ID для бизнеса · Client ID приложения (https://id.vk.ru/):"))
        self.vk_client_id = QLineEdit(s.get("vk_client_id", ""))
        self.vk_client_id.setPlaceholderText("например, 12345678")
        layout.addWidget(self.vk_client_id)
        layout.addWidget(QLabel("VK ID · доверенный Redirect URL:"))
        self.vk_redirect = QLineEdit(s.get("vk_redirect_uri", DEFAULT_VK_REDIRECT))
        layout.addWidget(self.vk_redirect)
        btn = QPushButton("Сохранить"); btn.clicked.connect(self.save); layout.addWidget(btn)

    def save(self):
        s = self.browser.settings
        s["dark_theme"] = self.cb_dark.isChecked(); s["adblock"] = self.cb_adblock.isChecked()
        s["userscripts"] = self.cb_scripts.isChecked(); s["voice"] = self.cb_voice.isChecked()
        s["history"] = self.cb_history.isChecked(); s["tray"] = self.cb_tray.isChecked()
        s["home_page"] = self.home_edit.text().strip() or "start"
        s["qwen_api_key"] = self.qwen_key.text().strip()
        s["qwen_model"] = self.qwen_model.text().strip() or "qwen-plus"
        s["vk_client_id"] = self.vk_client_id.text().strip()
        s["vk_redirect_uri"] = self.vk_redirect.text().strip() or DEFAULT_VK_REDIRECT
        save_settings(s)
        self.browser.blocker.enabled = s["adblock"]; self.browser.adept.voice_on = s["voice"]
        self.browser.adept.update_settings(s)
        self.browser.tray_set_enabled(s["tray"])
        self.browser.apply_theme(); self.accept()

# ---------- РАСШИРЕНИЯ ----------

class ExtensionsDialog(QDialog):
    def __init__(self, browser):
        super().__init__(browser); self.browser = browser
        self.setWindowTitle("Расширения Ace Fox"); self.resize(460, 480)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Скрипты из папки userscripts применяются к новым вкладкам.\n"
            "Настоящие расширения: скачай .crx или .zip с addons.opera.com и установи кнопкой ниже "
            "(поддерживается только Manifest V3)."))
        self.folder = APP_DIR/"userscripts"; self.folder.mkdir(exist_ok=True)
        self.ext_folder = APP_DIR/"extensions"; self.ext_folder.mkdir(exist_ok=True)
        self.list_widget = QListWidget()
        for f in sorted(self.folder.glob("*.js")):
            item = QListWidgetItem(self.list_widget)
            cb = QCheckBox(f.name)
            cb.setChecked(self.browser.settings["scripts"].get(f.name, True))
            cb.toggled.connect(lambda on, fn=f.name: self.toggle(fn, on))
            self.list_widget.setItemWidget(item, cb); item.setSizeHint(cb.sizeHint())
        layout.addWidget(self.list_widget)
        b1 = QPushButton("Добавить скрипт (.js)"); b1.clicked.connect(self.add_script)
        layout.addWidget(b1)
        b2 = QPushButton("🧩 Установить расширение из Opera (.crx / .zip)")
        b2.clicked.connect(self.install_crx); b2.setEnabled(HAS_EXTENSION_MANAGER)
        layout.addWidget(b2)
        if not HAS_EXTENSION_MANAGER:
            layout.addWidget(QLabel("Твоя версия PyQt6 не поддерживает настоящие расширения — "
                                    "обнови PyQt6: pip install -U PyQt6 PyQt6-WebEngine"))
        self.status_label = QLabel(""); layout.addWidget(self.status_label)

    def toggle(self, name: str, on: bool):
        self.browser.settings["scripts"][name] = on; save_settings(self.browser.settings)

    def add_script(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выбери скрипт", "", "JavaScript (*.js)")
        if not path: return
        target = self.folder/Path(path).name; shutil.copy(path, target)
        item = QListWidgetItem(self.list_widget)
        cb = QCheckBox(target.name); cb.setChecked(True)
        cb.toggled.connect(lambda on, fn=target.name: self.toggle(fn, on))
        self.list_widget.setItemWidget(item, cb); item.setSizeHint(cb.sizeHint())

    def install_crx(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выбери файл расширения", "",
                                              "Расширение (*.crx *.zip);;Все файлы (*)")
        if not path: return
        try:
            dest = self.unpack(Path(path))
            self.status_label.setText(f"Распаковано: {dest.name}, устанавливаю...")
            QApplication.processEvents()
            manager = QWebEngineProfile.defaultProfile().extensionManager()
            manager.loadFinished.connect(self.on_ext_loaded)
            manager.installExtension(str(dest))
        except Exception as e:
            self.status_label.setText(f"Ошибка: {e}")

    def unpack(self, src: Path) -> Path:
        data = src.read_bytes()
        if data[:4] == b"Cr24":
            idx = data.find(b"PK\x03\x04")
            if idx == -1: raise ValueError("Внутри CRX не найден ZIP")
            data = data[idx:]
        name = src.stem; dest = self.ext_folder/name
        if dest.exists(): shutil.rmtree(dest)
        dest.mkdir(parents=True)
        tmp = self.ext_folder/(name+".tmp.zip"); tmp.write_bytes(data)
        with zipfile.ZipFile(tmp) as z: z.extractall(dest)
        tmp.unlink()
        manifest = dest/"manifest.json"
        if not manifest.exists(): raise ValueError("В архиве нет manifest.json — это не расширение")
        try:
            info = json.loads(manifest.read_text(encoding="utf-8"))
            if info.get("manifest_version") != 3:
                raise ValueError("Это Manifest V"+str(info.get("manifest_version", "?"))+
                                 ". QtWebEngine поддерживает только Manifest V3.")
        except ValueError: raise
        except Exception: pass
        return dest

    def on_ext_loaded(self, extension):
        self.status_label.setText((f"✓ Установлено: {extension.name()}" if extension.isLoaded()
                                   else f"Не загрузилось: {extension.error()}"))

# ---------- БРАУЗЕР ----------

class WindowTitleBar(QWidget):
    """Своя плашка окна: иконка, название, свернуть/развернуть/закрыть + перетаскивание."""

    def __init__(self, window):
        super().__init__(window)
        self.win = window
        self._drag_offset = None
        self.setObjectName("titleBar")
        self.setFixedHeight(38)
        self.setStyleSheet(
            "QWidget#titleBar{background:#1b1d23;border-bottom:1px solid #2b2f38;}"
            "QLabel#titleText{color:#e7eaf0;font-size:12px;font-weight:600;}"
            "QPushButton#winBtn{background:transparent;border:none;color:#c8cfda;"
            "font-size:14px;border-radius:6px;}"
            "QPushButton#winBtn:hover{background:#2a2f38;color:#ffffff;}"
            "QPushButton#winClose{background:transparent;border:none;color:#c8cfda;"
            "font-size:14px;border-radius:6px;}"
            "QPushButton#winClose:hover{background:#c0392b;color:#ffffff;}")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 0, 6, 0)
        lay.setSpacing(8)
        icon_label = QLabel()
        pix = make_ace_fox_icon(64).pixmap(QSize(20, 20))
        if not pix.isNull():
            icon_label.setPixmap(pix)
        icon_label.setFixedSize(20, 20)
        lay.addWidget(icon_label)
        title = QLabel("Ace Fox")
        title.setObjectName("titleText")
        lay.addWidget(title)
        lay.addStretch(1)
        for text, tip, fn, name in (
            ("—", "Свернуть", self.win.showMinimized, "winBtn"),
            ("□", "Развернуть", self.toggle_max, "winBtn"),
            ("✕", "Закрыть", self.win.close, "winClose"),
        ):
            btn = QPushButton(text)
            btn.setObjectName(name)
            btn.setToolTip(tip)
            btn.setFixedSize(34, 26)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(fn)
            lay.addWidget(btn)

    def toggle_max(self):
        if self.win.isMaximized():
            self.win.showNormal()
        else:
            self.win.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.win.pos()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            if self.win.isMaximized():
                self.win.showNormal()
                self._drag_offset = QPointF(self.width() / 2, 19).toPoint()
            self.win.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_offset = None
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_max()
            event.accept()


class Browser(QMainWindow):
    def __init__(self, settings: dict):
        super().__init__()
        self.settings = settings
        self.account = load_account()
        self.history_entries = load_history()
        self.setWindowTitle("Ace Fox"); self.setWindowIcon(make_ace_fox_icon())
        self._really_quit = False; self.tray = None
        self._setup_tray()
        self._custom_frame = not settings.get("native_frame", False)
        if self._custom_frame:
            self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.resize(1200, 800)
        geo_hex = settings.get("window", "")
        if geo_hex:
            try: self.restoreGeometry(QByteArray.fromHex(bytes.fromhex(geo_hex)))
            except Exception: pass
        self.blocker = AdBlocker(); self.blocker.enabled = settings["adblock"]
        QWebEngineProfile.defaultProfile().setUrlRequestInterceptor(self.blocker)
        self.ad_label = QLabel("🛡 0"); self.ad_label.setToolTip("Заблокировано рекламных запросов")
        self.tabs = QTabWidget(); self.tabs.setTabsClosable(True); self.tabs.setMovable(True)
        self.tabs.setIconSize(QSize(16, 16)); self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.tabBarDoubleClicked.connect(lambda _: self.add_new_tab(self.settings["home_page"]))
        central = QWidget(); cl = QVBoxLayout(central)
        cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(0)
        self.title_bar = WindowTitleBar(self)
        if self._custom_frame:
            cl.addWidget(self.title_bar)
        cl.addWidget(self.tabs)
        self.find_bar = QWidget(); self.find_bar.setObjectName("findBar")
        fb = QHBoxLayout(self.find_bar); fb.setContentsMargins(6, 4, 6, 4)
        self.find_edit = QLineEdit(); self.find_edit.setPlaceholderText("Найти на странице… (Enter — далее)")
        self.find_edit.returnPressed.connect(self.find_next)
        b_next = QPushButton("↓"); b_next.clicked.connect(self.find_next)
        b_close = QPushButton("✕"); b_close.clicked.connect(self.hide_find_bar)
        fb.addWidget(self.find_edit); fb.addWidget(b_next); fb.addWidget(b_close)
        self.find_bar.hide(); cl.addWidget(self.find_bar); self.setCentralWidget(central)
        nav = QToolBar("Навигация"); nav.setMovable(False)
        cl.insertWidget(1 if self._custom_frame else 0, nav)
        for key, icon, tip, handler in [
            ("back", "←", "", lambda: self.current_browser().back()),
            ("fwd", "→", "", lambda: self.current_browser().forward()),
            ("reload", "⟳", "", lambda: self.current_browser().reload()),
            ("home", "🏠", "", lambda: self.navigate_to(self.settings["home_page"])),
            ("bookmark", "🔖", "Добавить/убрать закладку (Ctrl+D)", self.toggle_bookmark),
            ("account", "👤", "Аккаунт: регистрация и вход через VK ID", self.show_account),
            ("vk", "💬", "", self.toggle_vk_panel),
            ("ai", "🤖", "", self.toggle_adept_panel),
            ("music", "🎵", "Музыка Ace Fox — архив, плейлист и плееры", self.toggle_music_panel),
            ("cloud", "☁", "Облако Ace Fox — сжатое хранилище файлов", self.toggle_cloud_panel),
            ("streams", "📺", "Browstrim — стримь и смотри", self.toggle_streams_panel),
            ("settings", "⚙", "Настройки", self.show_settings),
            ("downloads", "📥", "Загрузки", self.toggle_downloads_panel),
            ("bookmarks", "📚", "Закладки", self.toggle_bookmarks_panel),
            ("history", "🕘", "История", self.toggle_history_panel),
            ("game", "⛏", "Шахта: генераторы и алмазы", self.toggle_game_panel)]:
            btn = QPushButton(icon)
            if tip: btn.setToolTip(tip)
            btn.clicked.connect(handler); nav.addWidget(btn)
        self.url_bar = QLineEdit(); self.url_bar.setObjectName("urlBar")
        self.url_bar.setPlaceholderText("Введите адрес или поисковый запрос")
        self.url_bar.returnPressed.connect(self.navigate)
        newtab_btn = QPushButton("+")
        newtab_btn.setToolTip("Новая вкладка (Ctrl+T)")
        newtab_btn.clicked.connect(lambda: self.add_new_tab(self.settings["home_page"]))
        nav.addWidget(self.url_bar); nav.addWidget(newtab_btn)
        timer = QTimer(self)
        timer.timeout.connect(lambda: self.ad_label.setText(f"🛡 {self.blocker.blocked}"))
        timer.start(1500)
        self.progress = QProgressBar(); self.progress.setFixedHeight(4)
        self.progress.setTextVisible(False); self.progress.setMaximum(100)
        self.statusBar().addPermanentWidget(self.progress); self.progress.hide()
        if self._custom_frame:
            self.statusBar().addPermanentWidget(QSizeGrip(self))
        self._build_panels()
        QWebEngineProfile.defaultProfile().downloadRequested.connect(self.on_download_requested)
        sc = [("Ctrl+T", lambda: self.add_new_tab(self.settings["home_page"])),
              ("Ctrl+W", lambda: self.close_tab(self.tabs.currentIndex())),
              ("Ctrl+R", lambda: self.current_browser().reload()),
              ("F5", lambda: self.current_browser().reload()),
              ("Ctrl+L", self.url_bar.setFocus), ("Ctrl+D", self.toggle_bookmark),
              ("Ctrl+=", self.zoom_in), ("Ctrl+-", self.zoom_out), ("Ctrl+0", self.zoom_reset),
              ("F11", self.toggle_fullscreen), ("Ctrl+Tab", self.next_tab),
              ("Ctrl+Shift+Tab", self.prev_tab), ("Ctrl+Shift+T", self.reopen_closed_tab),
              ("Ctrl+F", self.show_find_bar)]
        for seq, fn in sc: QShortcut(QKeySequence(seq), self, activated=fn)
        for n in range(1, 10):
            QShortcut(QKeySequence(f"Ctrl+{n}"), self,
                      activated=lambda checked=False, i=n: self.jump_to_tab(i))
        self.closed_tabs = []
        self.add_new_tab(self.settings["home_page"])
        self.tabs.currentChanged.connect(self.sync_url_bar)
        self.refresh_account_status()

    def _build_panels(self):
        self.vk_panel = QDockWidget("VK Мессенджер", self)
        self.vk_panel.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.vk_view = QWebEngineView(); self.vk_view.load(QUrl("https://vk.com/im"))
        self.vk_panel.setWidget(self.vk_view); self.vk_panel.setMinimumWidth(360)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.vk_panel); self.vk_panel.hide()
        self.adept_panel = QDockWidget("ponb — ассистент", self)
        w = QWidget(); al = QVBoxLayout(w)
        self.adept_output = QPlainTextEdit(); self.adept_output.setReadOnly(True)
        self.adept_input = QLineEdit(); self.adept_input.setPlaceholderText("Спроси ponb…")
        b = QPushButton("Спросить"); b.clicked.connect(self.send_adept)
        self.adept_input.returnPressed.connect(self.send_adept)
        self.adept_ai_btn = QPushButton("Проверяю локальный ИИ…")
        self.adept_ai_btn.clicked.connect(lambda: install_local_ai(self))
        al.addWidget(self.adept_output); al.addWidget(self.adept_input); al.addWidget(b)
        al.addWidget(self.adept_ai_btn)
        self.adept_panel.setWidget(w)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.adept_panel); self.adept_panel.hide()
        self.adept = ponbClient(self.settings); self.adept.voice_on = self.settings["voice"]
        self.adept.done.connect(self.show_adept_answer)
        self._refresh_ai_button()
        self.player = QMediaPlayer(); self.audio_out = QAudioOutput()
        self.player.setAudioOutput(self.audio_out); self.audio_out.setVolume(0.9)
        ensure_demo_tracks(); write_music_page()
        self.music_bridge = MusicBridge(self); self.music_channel = QWebChannel(self)
        self.music_channel.registerObject("musicBridge", self.music_bridge)
        self.music_panel = QDockWidget("🎵 Музыка Ace Fox", self)
        self.music_view = QWebEngineView(); self.music_view.page().setWebChannel(self.music_channel)
        self.music_view.load(QUrl.fromLocalFile(str(MUSIC_HTML_FILE)))
        self.music_panel.setWidget(self.music_view)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.music_panel); self.music_panel.hide()
        CLOUD_DIR.mkdir(exist_ok=True); write_cloud_page()
        self.cloud_bridge = CloudBridge(self); self.cloud_channel = QWebChannel(self)
        self.cloud_channel.registerObject("cloudBridge", self.cloud_bridge)
        self.cloud_panel = QDockWidget("☁ Облако Ace Fox", self)
        self.cloud_view = QWebEngineView(); self.cloud_view.page().setWebChannel(self.cloud_channel)
        self.cloud_view.load(QUrl.fromLocalFile(str(CLOUD_HTML_FILE)))
        self.cloud_panel.setWidget(self.cloud_view)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.cloud_panel); self.cloud_panel.hide()
        write_browstrim_page()
        self.stream_server = None; self.stream_port = None
        for p in STREAM_PORT_RANGE:
            try: self.stream_server = StreamServer(p); self.stream_port = p; break
            except OSError: continue
        self.broadcaster = None
        self.streams_bridge = StreamsBridge(self); self.streams_channel = QWebChannel(self)
        self.streams_channel.registerObject("streamsBridge", self.streams_bridge)
        self.streams_panel = QDockWidget("📺 Browstrim", self)
        self.streams_view = QWebEngineView(); self.streams_view.page().setWebChannel(self.streams_channel)
        self.streams_view.load(QUrl.fromLocalFile(str(STREAM_HTML_FILE)))
        self.streams_panel.setWidget(self.streams_view)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.streams_panel); self.streams_panel.hide()
        write_start_page()
        self.start_bridge = StartBridge(self); self.start_channel = QWebChannel(self)
        self.start_channel.registerObject("startBridge", self.start_bridge)
        for title, builder, area in [
            ("Загрузки", self._build_downloads, Qt.DockWidgetArea.LeftDockWidgetArea),
            ("Закладки", self._build_bookmarks, Qt.DockWidgetArea.LeftDockWidgetArea),
            ("История", self._build_history, Qt.DockWidgetArea.LeftDockWidgetArea),
            ("⛏ Шахта", lambda: GamePanel(), Qt.DockWidgetArea.RightDockWidgetArea)]:
            panel = QDockWidget(title, self); panel.setWidget(builder())
            self.addDockWidget(area, panel); panel.hide(); setattr(
                self, {"Загрузки": "downloads_panel", "Закладки": "bookmarks_panel",
                       "История": "history_panel", "⛏ Шахта": "game_panel"}[title], panel)
        self.refresh_bookmarks(); self.refresh_history()

    def _build_downloads(self):
        w = QWidget(); l = QVBoxLayout(w)
        self.downloads_list = QListWidget()
        btn = QPushButton("Открыть папку загрузок"); btn.clicked.connect(self.open_downloads_folder)
        l.addWidget(self.downloads_list); l.addWidget(btn); return w

    def _build_bookmarks(self):
        w = QWidget(); l = QVBoxLayout(w)
        self.bookmarks_list = QListWidget()
        self.bookmarks_list.itemDoubleClicked.connect(self.open_bookmark)
        btn = QPushButton("Удалить выбранную закладку"); btn.clicked.connect(self.delete_bookmark)
        l.addWidget(self.bookmarks_list); l.addWidget(btn); return w

    def _build_history(self):
        w = QWidget(); l = QVBoxLayout(w)
        self.history_list = QListWidget()
        self.history_list.itemDoubleClicked.connect(self.open_history_item)
        btn = QPushButton("Очистить историю"); btn.clicked.connect(self.clear_history)
        l.addWidget(self.history_list); l.addWidget(btn); return w

    # ----- вкладки -----

    def current_browser(self) -> QWebEngineView:
        return self.tabs.currentWidget()

    def resolve_url(self, url: str) -> QUrl:
        if url in ("start", ""):
            self.start_channel.registerObject("startBridge", self.start_bridge)
            return QUrl.fromLocalFile(str(START_HTML_FILE))
        return QUrl(url)

    def add_new_tab(self, url: str, view=None) -> QWebEngineView:
        if view is None: view = LinkTabView(self)
        self.load_userscripts(view)
        view.page().setWebChannel(self.start_channel)
        view.load(self.resolve_url(url))
        view.urlChanged.connect(self.update_url_bar); view.urlChanged.connect(self.record_history)
        view.titleChanged.connect(lambda t, v=view: self.rename_tab(v, t))
        view.iconChanged.connect(lambda icon, v=view: self.set_tab_icon(v, icon))
        view.loadProgress.connect(self.on_load_progress)
        url_str = url if isinstance(url, str) else url.toString()
        if (url_str == self.settings.get("home_page", "") or url_str.endswith(("start.html", "start.htm"))
                or url_str == "start"): title = "🏠 Старт"
        else: title = "Новая вкладка"
        idx = self.tabs.addTab(view, title); self.tabs.setCurrentIndex(idx)
        if url in ("start", ""): self.url_bar.setFocus()
        return view

    def close_tab(self, index: int):
        if self.tabs.count() > 1:
            url = self.tabs.widget(index).url().toString()
            start_url = QUrl.fromLocalFile(str(START_HTML_FILE)).toString()
            if url and url != start_url:
                self.closed_tabs.append(url); self.closed_tabs = self.closed_tabs[-20:]
            self.tabs.removeTab(index)

    def next_tab(self):
        self.tabs.setCurrentIndex((self.tabs.currentIndex()+1) % self.tabs.count())

    def prev_tab(self):
        self.tabs.setCurrentIndex((self.tabs.currentIndex()-1) % self.tabs.count())

    def jump_to_tab(self, n: int):
        if n == 9: self.tabs.setCurrentIndex(self.tabs.count()-1)
        elif self.tabs.count() >= n: self.tabs.setCurrentIndex(n-1)

    def reopen_closed_tab(self):
        if self.closed_tabs: self.add_new_tab(self.closed_tabs.pop())

    def show_find_bar(self):
        self.find_bar.show(); self.find_edit.setFocus()

    def find_next(self):
        if self.find_edit.text(): self.current_browser().page().findText(self.find_edit.text())

    def hide_find_bar(self):
        self.find_bar.hide(); self.current_browser().page().findText("")

    def on_load_progress(self, pct: int):
        self.progress.setVisible(0 < pct < 100); self.progress.setValue(pct)

    def showEvent(self, event):
        super().showEvent(event)
        if not self._custom_frame:
            return
        try:
            import ctypes
            hwnd = int(self.winId())
            # Windows 11: скругление краёв окна (DWMWCP_ROUND)
            val = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(val), ctypes.sizeof(val))
            # тёмный заголовок для рамки
            dark = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(dark), ctypes.sizeof(dark))
        except Exception:
            pass

    # ----- СИСТЕМНЫЙ ТРЕЙ -----

    def _setup_tray(self):
        if not self.settings.get("tray", True) or self.tray is not None:
            return
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self.tray = QSystemTrayIcon(make_ace_fox_icon(), self)
        self.tray.setToolTip(f"Ace Fox v{APP_VERSION}")
        menu = QMenu()
        act_open = QAction("Открыть Ace Fox", self)
        act_open.triggered.connect(self.show_from_tray)
        act_new = QAction("Новая вкладка", self)
        act_new.triggered.connect(self._tray_new_tab)
        act_quit = QAction("Выход", self)
        act_quit.triggered.connect(self.quit_app)
        menu.addAction(act_open); menu.addAction(act_new)
        menu.addSeparator(); menu.addAction(act_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def tray_set_enabled(self, on: bool):
        if on:
            self._setup_tray()
        elif self.tray is not None:
            self.tray.hide(); self.tray.deleteLater(); self.tray = None

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.ActivationReason.Trigger,
                      QSystemTrayIcon.ActivationReason.DoubleClick):
            self.show_from_tray()

    def _tray_new_tab(self):
        self.show_from_tray()
        self.add_new_tab(self.settings["home_page"])

    def show_from_tray(self):
        self.showNormal(); self.raise_(); self.activateWindow()

    def quit_app(self):
        self._really_quit = True
        if self.tray is not None:
            self.tray.hide()
        self.close()

    def hide_to_tray(self) -> bool:
        if not self.settings.get("tray", True) or self.tray is None or self._really_quit:
            return False
        self.hide()
        if not getattr(self, "_tray_hint_shown", False):
            self._tray_hint_shown = True
            self.tray.showMessage(
                "Ace Fox остаётся в трее",
                "Двойной клик по значку — открыть, правый клик — меню, «Выход» — закрыть.",
                QSystemTrayIcon.MessageIcon.Information, 4000)
        return True

    def closeEvent(self, event):
        if self.hide_to_tray():
            event.ignore()
            return
        if self.broadcaster is not None:
            self.broadcaster.stop(); self.broadcaster = None
        urls = [self.tabs.widget(i).url().toString() for i in range(self.tabs.count())]
        try: SESSION_FILE.write_text(json.dumps(urls, ensure_ascii=False), encoding="utf-8")
        except Exception: pass
        self.settings["window"] = bytes(self.saveGeometry()).hex(); save_settings(self.settings)
        super().closeEvent(event)

    # ----- навигация -----

    def navigate(self):
        text = self.url_bar.text().strip()
        if not text: return
        if "://" not in text and not text.startswith("www."):
            if " " in text or "." not in text: text = "https://yandex.ru/search/?text=" + text
        self.current_browser().load(QUrl(text))

    def navigate_to(self, url: str):
        self.current_browser().load(self.resolve_url(url))

    def update_url_bar(self, url: QUrl):
        if self.current_browser() is self.sender(): self.url_bar.setText(url.toString())

    def sync_url_bar(self, _):
        self.url_bar.setText(self.current_browser().url().toString())

    def set_tab_icon(self, view, icon):
        idx = self.tabs.indexOf(view)
        if idx != -1: self.tabs.setTabIcon(idx, icon)

    def rename_tab(self, view, title):
        idx = self.tabs.indexOf(view)
        if idx != -1: self.tabs.setTabText(idx, title[:20] or "Новая вкладка")

    # ----- история -----

    def record_history(self, url: QUrl):
        if not self.settings.get("history", True) or url.scheme() not in ("http", "https"): return
        entry = {"time": datetime.datetime.now().strftime("%d.%m %H:%M"), "url": url.toString()}
        self.history_entries.append(entry)
        if len(self.history_entries) > 500: self.history_entries = self.history_entries[-500:]
        save_history(self.history_entries)
        self.history_list.insertItem(0, QListWidgetItem(f"{entry['time']}  {entry['url']}"))

    def refresh_history(self):
        self.history_list.clear()
        for e in reversed(self.history_entries[-200:]):
            self.history_list.addItem(QListWidgetItem(f"{e['time']}  {e['url']}"))

    def open_history_item(self, item):
        self.add_new_tab(item.text().split("  ", 1)[-1])

    def clear_history(self):
        self.history_entries = []; save_history([]); self.history_list.clear()

    # ----- закладки -----

    def toggle_bookmark(self):
        url = self.current_browser().url().toString()
        if url.scheme() not in ("http", "https"): return
        bm = self.settings.get("bookmarks", [])
        existing = next((i for i, b in enumerate(bm) if b.get("url") == url), None)
        if existing is not None:
            bm.pop(existing); self.statusBar().showMessage("Закладка удалена", 3000)
        else:
            title = self.current_browser().page().title() or url
            bm.append({"url": url, "title": title[:40]})
            self.statusBar().showMessage("Добавлено в закладки 🔖", 3000)
        self.settings["bookmarks"] = bm; save_settings(self.settings); self.refresh_bookmarks()

    def refresh_bookmarks(self):
        self.bookmarks_list.clear()
        for b in self.settings.get("bookmarks", []):
            self.bookmarks_list.addItem(QListWidgetItem(f"🔖 {b.get('title', b['url'])}"))

    def open_bookmark(self, item):
        idx = self.bookmarks_list.row(item); bm = self.settings.get("bookmarks", [])
        if 0 <= idx < len(bm): self.add_new_tab(bm[idx]["url"])

    def delete_bookmark(self):
        idx = self.bookmarks_list.currentRow(); bm = self.settings.get("bookmarks", [])
        if 0 <= idx < len(bm):
            bm.pop(idx); self.settings["bookmarks"] = bm
            save_settings(self.settings); self.refresh_bookmarks()

    # ----- зум и полный экран -----

    def zoom_in(self):
        v = self.current_browser(); v.setZoomFactor(min(3.0, v.zoomFactor()+0.1))

    def zoom_out(self):
        v = self.current_browser(); v.setZoomFactor(max(0.3, v.zoomFactor()-0.1))

    def zoom_reset(self):
        self.current_browser().setZoomFactor(1.0)

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    # ----- пользовательские скрипты -----

    def load_userscripts(self, view):
        if not self.settings["userscripts"]: return
        folder = APP_DIR/"userscripts"
        if not folder.exists(): return
        for f in sorted(folder.glob("*.js")):
            if not self.settings["scripts"].get(f.name, True): continue
            script = QWebEngineScript()
            script.setName(f.stem); script.setSourceCode(f.read_text(encoding="utf-8"))
            script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
            script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
            script.setRunsOnSubFrames(False)
            view.page().scripts().insert(script)

    # ----- ponb -----

    def toggle_adept_panel(self):
        self.adept_panel.setVisible(not self.adept_panel.isVisible())

    def _refresh_ai_button(self):
        btn = getattr(self, "adept_ai_btn", None)
        if btn is None:
            return
        installed, running, _ = local_ai_state()
        if running:
            btn.setText("Локальный ИИ работает")
            btn.setEnabled(False)
        else:
            btn.setText("Установить локальный ИИ (~2 ГБ)")
            btn.setEnabled(True)

    def send_adept(self):
        q = self.adept_input.text().strip()
        if not q: return
        self.adept_input.clear()
        self.adept_output.appendPlainText(f"Ты: {q}\nponb думает…")
        page = ""
        try: page = self.current_browser().url().toString()
        except Exception: page = ""
        self.adept.ask(q, page)

    def show_adept_answer(self, reply, wav_path, url):
        self.adept_output.appendPlainText(f"ponb: {reply}\n")
        if url: self.add_new_tab(url)
        if wav_path and self.adept.voice_on:
            self.player.stop(); self.player.setSource(QUrl.fromLocalFile(wav_path)); self.player.play()

    # ----- панели -----

    def toggle_music_panel(self):
        self.music_panel.setVisible(not self.music_panel.isVisible())
        if self.music_panel.isVisible(): self.music_view.reload()

    def toggle_cloud_panel(self):
        self.cloud_panel.setVisible(not self.cloud_panel.isVisible())
        if self.cloud_panel.isVisible(): self.cloud_view.reload()

    def toggle_streams_panel(self):
        self.streams_panel.setVisible(not self.streams_panel.isVisible())
        if self.streams_panel.isVisible(): self.streams_view.reload()

    def toggle_downloads_panel(self):
        self.downloads_panel.setVisible(not self.downloads_panel.isVisible())

    def toggle_vk_panel(self):
        self.vk_panel.setVisible(not self.vk_panel.isVisible())

    def toggle_bookmarks_panel(self):
        self.bookmarks_panel.setVisible(not self.bookmarks_panel.isVisible())

    def toggle_history_panel(self):
        self.history_panel.setVisible(not self.history_panel.isVisible())

    def toggle_game_panel(self):
        self.game_panel.setVisible(not self.game_panel.isVisible())

    def open_downloads_folder(self):
        folder = Path.home()/"Downloads"
        if os.name == "nt": subprocess.Popen(f'explorer "{folder}"')
        else: subprocess.Popen(["xdg-open", str(folder)])

    def on_download_requested(self, download: QWebEngineDownloadRequest):
        download.setDownloadDirectory(str(Path.home()/"Downloads"))
        name = download.downloadFileName() or "file"; download.accept()
        item = QListWidgetItem(f"⏳ {name} — 0%"); self.downloads_list.insertItem(0, item)
        def upd():
            total = download.totalBytes() or 1
            item.setText(f"⏳ {name} — {int(download.receivedBytes()*100/total)}%")
        def fin():
            ok = download.state() == QWebEngineDownloadRequest.DownloadState.DownloadCompleted
            item.setText((f"✓ {name} — готово" if ok else f"✗ {name} — не скачалось"))
        download.receivedBytesChanged.connect(upd); download.stateChanged.connect(fin)

    # ----- аккаунт и настройки -----

    def refresh_account_status(self):
        if self.account:
            self.statusBar().showMessage(f"VK ID: {self.account.get('name', '')} — вход выполнен")
        else:
            self.statusBar().showMessage("Все функции бесплатны · Вход через VK ID")

    def show_account(self):
        AccountDialog(self).exec()

    def show_settings(self):
        SettingsDialog(self).exec()

    def show_extensions(self):
        ExtensionsDialog(self).exec()

    def apply_theme(self):
        QApplication.instance().setStyleSheet(DARK_STYLE if self.settings["dark_theme"] else "")

APP_VERSION = "1.4"

UPDATE_API = "https://api.github.com/repos/arvenik/brawser-ace-fox-/releases/latest"
RELEASES_URL = "https://github.com/arvenik/brawser-ace-fox-/releases/latest"

def version_key(v: str):
    v = (v or "").strip().lstrip("vV")
    m = re.match(r"^(\d+(?:\.\d+)*)(.*)$", v)
    if not m:
        return ((0,), v.lower())
    return (tuple(int(x) for x in m.group(1).split(".")), m.group(2).strip().lower())

class UpdateChecker(QObject):
    found = pyqtSignal(str, str, str)

    def start(self):
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            req = urllib.request.Request(UPDATE_API, headers={
                "User-Agent": "AceFox", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(req, timeout=7) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            tag = str(data.get("tag_name") or "")
            if not tag:
                return
            if version_key(tag) > version_key(APP_VERSION):
                zip_url = ""
                for asset in (data.get("assets") or []):
                    if str(asset.get("name") or "").lower().endswith(".zip"):
                        zip_url = asset.get("browser_download_url") or ""
                        break
                self.found.emit(tag.lstrip("vV").strip(),
                                data.get("html_url") or RELEASES_URL, zip_url)
        except Exception:
            return

def local_update_base() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return RES_DIR


def find_local_update():
    """Ищет локальное обновление рядом с приложением: папку update/updates или zip-архив."""
    base = local_update_base()
    for name in ("update", "updates"):
        folder = base / name
        ver = folder / "version.txt"
        if ver.is_file():
            try:
                value = ver.read_text(encoding="utf-8").lstrip("\ufeff").strip().splitlines()[0].strip()
            except Exception:
                value = ""
            if value:
                return value, folder
    zips = sorted(base.glob("AceFox-*.zip")) + sorted(base.glob("update*.zip"))
    for z in zips:
        try:
            with zipfile.ZipFile(z) as arc:
                candidate = next(
                    (n for n in arc.namelist()
                     if n.lower().endswith("version.txt") and n.count("/") <= 1), None)
                if candidate is None:
                    continue
                value = arc.read(candidate).decode("utf-8").lstrip("\ufeff").strip().splitlines()[0].strip()
                if value:
                    return value, z
        except Exception:
            continue
    return None


def apply_local_update(source: Path, parent) -> bool:
    """Заменяет файлы приложения из локальной папки или архива и перезапускает браузер."""
    if not getattr(sys, "frozen", False):
        QMessageBox.information(parent, "Обновление",
                                "Замена файлов работает в установленной версии Ace Fox.")
        return False
    app_dir = Path(sys.executable).parent
    work = Path(tempfile.gettempdir()) / "acefox_update"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)

    if source.is_dir():
        root = source
    else:
        try:
            with zipfile.ZipFile(source) as archive:
                archive.extractall(work / "files")
        except Exception:
            QMessageBox.warning(parent, "Обновление", "Архив обновления повреждён.")
            return False
        root = work / "files"
        inner = list(root.iterdir())
        if len(inner) == 1 and inner[0].is_dir():
            root = inner[0]

    script = work / "update.cmd"
    pid = os.getpid()
    exe = app_dir / "Ace Fox.exe"
    script.write_text(
        "@echo off\r\n"
        ":wait\r\n"
        f'tasklist /FI "PID eq {pid}" | find "{pid}" >nul\r\n'
        "if not errorlevel 1 (\r\n"
        "  timeout /t 1 /nobreak >nul\r\n"
        "  goto wait\r\n"
        ")\r\n"
        f'robocopy "{root}" "{app_dir}" /E /NFL /NDL /NJH /NJS /NP /R:3 /W:1\r\n'
        f'start "" "{exe}"\r\n'
        'del "%~f0"\r\n',
        encoding="utf-8")
    subprocess.Popen(["cmd", "/c", str(script)],
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return True


def check_updates(parent):
    local = find_local_update()
    if local:
        version, source = local
        if version_key(version) > version_key(APP_VERSION):
            msg = QMessageBox(parent)
            msg.setWindowTitle("Обновление Ace Fox")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText(f"Найдено обновление Ace Fox v{version} (у вас v{APP_VERSION}).")
            msg.setInformativeText(
                "Файлы браузера заменятся на новые и он перезапустится. "
                "Скачивать ничего не нужно — обновление уже лежит рядом.")
            install_btn = msg.addButton("Обновить", QMessageBox.ButtonRole.AcceptRole)
            msg.addButton("Позже", QMessageBox.ButtonRole.RejectRole)
            msg.setDefaultButton(install_btn)
            msg.exec()
            if msg.clickedButton() is install_btn:
                if apply_local_update(source, parent):
                    QApplication.quit()
            return

    checker = UpdateChecker(parent)

    def show(latest: str, url: str, zip_url: str):
        if parent.settings.get("skip_update") == latest:
            return
        msg = QMessageBox(parent)
        msg.setWindowTitle("Доступно обновление Ace Fox")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText(f"У вас Ace Fox v{APP_VERSION}, а уже вышла версия v{latest}.")
        msg.setInformativeText(
            "Браузер сам ничего не скачивает: скачайте обновление со страницы релиза "
            "и положите папку update рядом с Ace Fox.exe.")
        page_btn = msg.addButton("Страница релиза", QMessageBox.ButtonRole.ActionRole)
        msg.addButton("Позже", QMessageBox.ButtonRole.RejectRole)
        never = msg.addButton("Не напоминать", QMessageBox.ButtonRole.DestructiveRole)
        msg.setDefaultButton(page_btn)
        msg.exec()
        clicked = msg.clickedButton()
        if clicked is page_btn:
            QDesktopServices.openUrl(QUrl(url or RELEASES_URL))
        elif clicked is never:
            parent.settings["skip_update"] = latest
            try: save_settings(parent.settings)
            except Exception: pass

    checker.found.connect(show)
    checker.start()
    parent._update_checker = checker


def show_welcome():
    msg = QMessageBox()
    msg.setWindowTitle(f"Ace Fox v{APP_VERSION}")
    msg.setText(f"🦊 Добро пожаловать в Ace Fox v{APP_VERSION}!")
    msg.setInformativeText(
        "Что нового в 1.4:\n"
        "  • Вход через VK ID для бизнеса настроен под отдельное приложение Ace Fox (ID 54994168)\n"
        "  • Trusted Redirect URL приложения: https://arvenik.github.io/brawser-ace-fox-/vk-callback.html\n"
        "  • Rust-ядро фильтрации рекламы (acefox_core.dll)\n"
        "  • APK для Android без Premium\n"
        "  • Все функции по-прежнему бесплатны\n\n"
        "Приятного пользования!"
    )
    msg.setIcon(QMessageBox.Icon.Information)
    msg.setStandardButtons(QMessageBox.StandardButton.Ok)
    msg.exec()

if __name__ == "__main__":
    if "--check-update" in sys.argv:
        print(find_local_update())
        sys.exit(0)
    settings = load_settings()
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_ShareOpenGLContexts)
    if settings["dark_theme"]: sys.argv += ["--force-dark-mode"]
    sys.argv += ["--disable-gpu"]
    app = QApplication(sys.argv)
    app.setWindowIcon(make_ace_fox_icon())
    write_splash_page()
    window = Browser(settings)
    QTimer.singleShot(2500, lambda: check_updates(window))
    show_welcome()
    window.apply_theme()
    splash = SplashWindow()
    splash.revealing.connect(window.show)
    splash.finished.connect(splash.deleteLater)
    splash.show()
    sys.exit(app.exec())
