"""
utils.py — Yardımcı fonksiyonlar
"""

import os
import json
import logging
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
CONFIG_DIR = BASE_DIR / "config"
SETTINGS_PATH = CONFIG_DIR / "settings.json"
VIDEO_LIST_PATH = CONFIG_DIR / "video_list.json"

SUPPORTED_FORMATS = (".mp4", ".mov", ".avi", ".mkv", ".m4v")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


def load_settings() -> dict:
    """settings.json dosyasını yükle. Yoksa varsayılan değerleri döndür."""
    defaults = {
        "video_folder": str(Path.home() / "Movies" / "GozTakip"),
        "face_missing_threshold": 1.5,
        "check_interval": 0.05,
        "show_camera_preview": False,
        "autostart_on_launch": False,
        "shuffle_videos": False,
        "language": "tr",
    }
    if SETTINGS_PATH.exists():
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            defaults.update(data)
        except Exception:
            pass
    return defaults


def save_settings(settings: dict) -> None:
    """Ayarları settings.json dosyasına kaydet."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)


def load_video_list() -> list:
    """Kayıtlı video listesini yükle."""
    if VIDEO_LIST_PATH.exists():
        try:
            with open(VIDEO_LIST_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data.get("videos", [])
        except Exception:
            pass
    return []


def save_video_list(videos: list) -> None:
    """Video listesini kaydet."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(VIDEO_LIST_PATH, "w", encoding="utf-8") as f:
        json.dump({"videos": videos}, f, indent=2, ensure_ascii=False)


def scan_video_folder(folder: str) -> list:
    """Klasördeki desteklenen video dosyalarını tara."""
    folder_path = Path(folder).expanduser()
    if not folder_path.exists():
        folder_path.mkdir(parents=True, exist_ok=True)
        return []
    videos = [
        str(p) for p in sorted(folder_path.iterdir())
        if p.suffix.lower() in SUPPORTED_FORMATS and not p.name.startswith(".")
    ]
    return videos


def open_file_in_default_app(path: str) -> None:
    """Dosyayı macOS varsayılan uygulamasıyla aç."""
    os.system(f'open "{path}"')


def stop_video_players() -> None:
    """Yaygın macOS video oynatıcılarını durdur."""
    players = [
        ("QuickTime Player", "stop every document"),
        ("IINA", "stop"),
        ("VLC", "stop"),
    ]
    for app, cmd in players:
        os.system(
            f"osascript -e 'tell application \"{app}\" to {cmd}' 2>/dev/null"
        )