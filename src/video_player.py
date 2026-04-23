"""
video_player.py — Video oynatıcı kontrolcüsü
"""

import os
import random
from src.utils import (
    get_logger,
    scan_video_folder,
    load_video_list,
    save_video_list,
    open_file_in_default_app,
    stop_video_players,
)

log = get_logger("video_player")


class VideoPlayer:
    """
    Video listesini yönetir ve oynatma/durdurma işlemlerini yapar.
    macOS varsayılan oynatıcısını (QuickTime / IINA / VLC) kullanır.
    """

    def __init__(self, settings: dict):
        self.settings = settings
        self._playing = False
        self._current: str | None = None
        self._index = 0
        self._videos: list[str] = []
        self._load_videos()

    # ── public API ────────────────────────────────────────────────────────────

    def play_next(self) -> None:
        """Sıradaki videoyu oynat."""
        if not self._videos:
            log.warning("Oynatılacak video yok.")
            return
        if self.settings.get("shuffle_videos", False):
            path = random.choice(self._videos)
        else:
            path = self._videos[self._index % len(self._videos)]
            self._index += 1

        self.stop()
        self._current = path
        self._playing = True
        open_file_in_default_app(path)
        log.info(f"Oynatılıyor: {os.path.basename(path)}")

    def stop(self) -> None:
        """Oynatmayı durdur."""
        if self._playing:
            stop_video_players()
            self._playing = False
            self._current = None
            log.info("Video durduruldu.")

    def reload(self, settings: dict) -> None:
        """Ayarlar değişince video listesini yeniden yükle."""
        self.settings = settings
        self._load_videos()

    def add_video(self, path: str) -> None:
        """Manuel olarak video ekle ve kaydet."""
        if path not in self._videos:
            self._videos.append(path)
            save_video_list(self._videos)

    def remove_video(self, path: str) -> None:
        if path in self._videos:
            self._videos.remove(path)
            save_video_list(self._videos)

    @property
    def is_playing(self) -> bool:
        return self._playing

    @property
    def current_video(self) -> str | None:
        return self._current

    @property
    def videos(self) -> list[str]:
        return list(self._videos)

    @property
    def count(self) -> int:
        return len(self._videos)

    # ── internal ──────────────────────────────────────────────────────────────

    def _load_videos(self) -> None:
        """Klasörü tara, kayıtlı listeyle birleştir."""
        folder = self.settings.get("video_folder", "~/Movies/GozTakip")
        from_folder = scan_video_folder(folder)
        from_list = load_video_list()
        # Birleştir, tekrarları kaldır, sırayla koru
        combined = list(dict.fromkeys(from_folder + from_list))
        self._videos = [v for v in combined if os.path.exists(v)]
        log.info(f"{len(self._videos)} video yüklendi.")