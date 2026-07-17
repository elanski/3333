from telethon import TelegramClient
from telethon.sessions import StringSession
import json
import os
import sys
from pathlib import Path


def _resolve_base_dir() -> Path:
    """Return directory where 'config' lives for both dev and PyInstaller builds.

    Preference order in packaged builds:
    1) External alongside the executable (dist/.../config)
    2) Internal bundled (_MEIPASS/config)
    3) Dev fallback: alongside source
    """
    # Packaged (one-dir/one-file)
    if getattr(sys, "frozen", False):
        # 1) Prefer external next to the executable, so users can override config
        exedir = Path(sys.executable).parent
        if (exedir / "config").exists():
            return exedir
        # 2) Fall back to internal bundled data
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass and (Path(meipass) / "config").exists():
            return Path(meipass)
    # 3) Dev layout: Deskgram2-Lite/config alongside this file
    here = Path(__file__).parent
    if (here / "config").exists():
        return here
    up = here.parent
    if (up / "config").exists():
        return up
    return here

BASE_DIR = _resolve_base_dir()
CONFIG_PATH = str(BASE_DIR / "config" / "settings.json")

def load_config():
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"Файл {CONFIG_PATH} не найден. Создайте его с параметрами api_id и api_hash.")
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def get_phone():
    config = load_config()
    return config.get("phone", "")

def get_client(session_name="default"):
    config = load_config()
    api_id = config.get("api_id")
    api_hash = config.get("api_hash")
    if not api_id or not api_hash:
        raise ValueError("api_id and api_hash must be set in settings.json")
    api_id = int(api_id)

    session_file = str(BASE_DIR / "config" / f"{session_name}.session")
    session_string = ""
    if os.path.exists(session_file):
        try:
            with open(session_file, "r", encoding="utf-8") as f:
                session_string = f.read()
        except Exception:
            session_string = ""
    if session_string and len(session_string) > 16:
        client = TelegramClient(StringSession(session_string), api_id, api_hash)
    else:
        client = TelegramClient(StringSession(), api_id, api_hash)

    return client

def save_session(client, session_name="default"):
    session_string = client.session.save()
    os.makedirs(str(BASE_DIR / "config"), exist_ok=True)
    with open(str(BASE_DIR / "config" / f"{session_name}.session"), "w", encoding="utf-8") as f:
        f.write(session_string)
