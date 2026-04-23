import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import rumps
from src.gui_window import SplitWindow
from src.utils import get_logger, load_settings, save_settings, scan_video_folder

log = get_logger("gui")

class GozTakipApp(rumps.App):
    def __init__(self, window):
        super().__init__(name="Göz Takip", title="👁", quit_button=None)
        self.settings = load_settings()
        self.window = window
        self.window.on_face_lost  = self._on_face_lost
        self.window.on_face_found = self._on_face_found
        self._active = False
        self._video_count = len(window._videos)
        self._build_menu()

    def _build_menu(self):
        self._status_item = rumps.MenuItem("● Beklemede")
        self._status_item.set_callback(None)
        self._toggle_item = rumps.MenuItem("▶  Takibi Başlat", callback=self._toggle_tracking)
        self._video_count_item = rumps.MenuItem(f"🎬  {self._video_count} video hazır")
        self._video_count_item.set_callback(None)

        videos_menu = rumps.MenuItem("Videolar")
        videos_menu["📂  Video Klasörünü Aç"] = rumps.MenuItem("📂  Video Klasörünü Aç", callback=self._open_video_folder)
        videos_menu["🔄  Listeyi Yenile"] = rumps.MenuItem("🔄  Listeyi Yenile", callback=self._reload_videos)

        settings_menu = rumps.MenuItem("Ayarlar")
        settings_menu["⏱  Gecikme Süresini Ayarla"] = rumps.MenuItem("⏱  Gecikme Süresini Ayarla", callback=self._set_threshold)
        self._shuffle_item = rumps.MenuItem("🔀  Karışık Sıra", callback=self._toggle_shuffle)
        settings_menu["🔀  Karışık Sıra"] = self._shuffle_item

        self.menu = [
            self._status_item, None,
            self._toggle_item, None,
            self._video_count_item,
            videos_menu, None,
            settings_menu, None,
            rumps.MenuItem("❌  Çıkış", callback=self._quit),
        ]

    def _toggle_tracking(self, _):
        if self._active: self._stop_tracking()
        else: self._start_tracking()

    def _start_tracking(self):
        import cv2, threading, time
        self.window._cap_cam = cv2.VideoCapture(0)
        if not self.window._cap_cam.isOpened():
            rumps.alert(title="Kamera Hatası", message="Sistem Tercihleri → Güvenlik → Kamera → Terminal")
            return
        self.window._cap_cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.window._cap_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.window._running = True
        self.window._face_last_seen = time.time()
        self.window._detect_thread = threading.Thread(target=self.window._detect_loop, daemon=True)
        self.window._detect_thread.start()
        self._active = True
        self.title = "👁"
        self._toggle_item.title = "⏹  Takibi Durdur"
        self._status_item.title = "👁  İzleniyor"

    def _stop_tracking(self):
        self.window.stop()
        self._active = False
        self.title = "👁"
        self._toggle_item.title = "▶  Takibi Başlat"
        self._status_item.title = "● Beklemede"

    def _on_face_lost(self):
        self.title = "▶"
        self._status_item.title = "▶  Video Oynatılıyor"

    def _on_face_found(self):
        self.title = "👁"
        self._status_item.title = "👁  İzleniyor"

    def _reload_videos(self, _=None):
        folder = self.settings.get("video_folder", "~/Movies/GozTakip")
        videos = scan_video_folder(folder)
        self.window.set_videos(videos)
        self._video_count = len(videos)
        self._video_count_item.title = f"🎬  {self._video_count} video hazır"
        rumps.notification(title="Göz Takip", subtitle="Liste güncellendi", message=f"{self._video_count} video bulundu.", sound=False)

    def _open_video_folder(self, _):
        import os
        folder = os.path.expanduser(self.settings.get("video_folder", "~/Movies/GozTakip"))
        os.makedirs(folder, exist_ok=True)
        os.system(f'open "{folder}"')

    def _set_threshold(self, _):
        current = self.settings.get("face_missing_threshold", 3.0)
        r = rumps.Window(title="Gecikme Süresi", message=f"Kaç saniye?\nŞu an: {current}s",
                         default_text=str(current), ok="Kaydet", cancel="İptal", dimensions=(200, 24)).run()
        if r.clicked:
            try:
                val = max(0.5, float(r.text.strip()))
                self.settings["face_missing_threshold"] = val
                self.window.update_settings(self.settings)
                save_settings(self.settings)
            except ValueError:
                rumps.alert("Geçersiz değer")

    def _toggle_shuffle(self, _):
        self.settings["shuffle_videos"] = not self.settings.get("shuffle_videos", False)
        save_settings(self.settings)
        on = self.settings["shuffle_videos"]
        self._shuffle_item.title = f"🔀  Karışık Sıra {'✓' if on else ''}"

    def _quit(self, _):
        self._stop_tracking()
        rumps.quit_application()
