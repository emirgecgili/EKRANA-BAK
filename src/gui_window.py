"""
gui_window.py — Tam ekran pencere: sol kamera | sağ video
OpenCV ana thread'de çalışır, yüz tespiti arka planda yapılır.
"""

import cv2
import threading
import time
import numpy as np
import os
from src.utils import get_logger

log = get_logger("gui_window")

SUPPORTED_FORMATS = (".mp4", ".mov", ".avi", ".mkv", ".m4v")


class SplitWindow:
    def __init__(self, settings: dict):
        self.settings  = settings
        self.threshold = settings.get("face_missing_threshold", 3.0)
        self.interval  = settings.get("check_interval", 0.033)

        self._running        = False
        self._show_video     = False
        self._face_present   = True
        self._face_last_seen = time.time()
        self._lost_notified  = False

        self._cap_cam: cv2.VideoCapture | None = None
        self._cap_vid: cv2.VideoCapture | None = None
        self._videos: list[str] = []
        self._video_index = 0

        # Yüz tespiti sonucu (thread-safe basit flag)
        self._face_found_flag = True
        self._faces_rects     = []
        self._detect_lock     = threading.Lock()

        self._detector = self._load_detector()
        self._detect_thread: threading.Thread | None = None

        self.on_face_lost  = None
        self.on_face_found = None

    # ── Public API ────────────────────────────────────────────────────────────

    def set_videos(self, videos: list[str]) -> None:
        self._videos = videos

    def start(self) -> bool:
        if self._running:
            return True
        self._cap_cam = cv2.VideoCapture(0)
        if not self._cap_cam.isOpened():
            log.error("Kamera açılamadı.")
            return False
        self._cap_cam.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
        self._cap_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self._running        = True
        self._face_last_seen = time.time()

        # Yüz tespiti ayrı thread'de
        self._detect_thread = threading.Thread(target=self._detect_loop, daemon=True)
        self._detect_thread.start()

        # Ana pencere döngüsü — ANA THREAD'DE çalışır
        self._main_loop()
        return True

    def stop(self) -> None:
        self._running = False
        self._release_video()
        if self._cap_cam:
            self._cap_cam.release()
            self._cap_cam = None
        cv2.destroyAllWindows()
        log.info("Pencere kapatıldı.")

    def update_settings(self, settings: dict) -> None:
        self.settings  = settings
        self.threshold = settings.get("face_missing_threshold", 3.0)

    @property
    def is_running(self) -> bool:
        return self._running

    # ── Ana pencere döngüsü (main thread) ────────────────────────────────────

    def _main_loop(self) -> None:
        win = "EKRANA BAK"
        cv2.namedWindow(win, cv2.WINDOW_NORMAL)
        cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

        while self._running:
            ret, cam_frame = self._cap_cam.read()
            if not ret:
                time.sleep(self.interval)
                continue

            cam_frame = cv2.flip(cam_frame, 1)
            h, w = cam_frame.shape[:2]

            # Tespit sonucunu al
            with self._detect_lock:
                face_found = self._face_found_flag
                faces      = list(self._faces_rects)

            now = time.time()

            # Durum güncelle
            if face_found:
                self._face_last_seen = now
                if not self._face_present:
                    self._face_present  = True
                    self._lost_notified = False
                    self._show_video    = False
                    self._release_video()
                    if self.on_face_found:
                        threading.Thread(target=self.on_face_found, daemon=True).start()
            else:
                elapsed = now - self._face_last_seen
                if elapsed >= self.threshold and not self._lost_notified:
                    self._face_present  = False
                    self._lost_notified = True
                    self._show_video    = True
                    self._open_next_video()
                    if self.on_face_lost:
                        threading.Thread(target=self.on_face_lost, daemon=True).start()

            # Yüz kutularını çiz
            for (x, y, fw, fh) in faces:
                cv2.rectangle(cam_frame, (x, y), (x+fw, y+fh), (0, 220, 0), 2)

            # Geri sayım overlay
            if not self._face_present:
                pass
            elif not face_found:
                elapsed = now - self._face_last_seen
                remaining = max(0.0, self.threshold - elapsed)
                self._draw_countdown(cam_frame, remaining)

            self._draw_status(cam_frame, face_found)

            # Sağ panel
            right = self._get_video_frame(h, w) if self._show_video else self._black(h, w)

            combined = np.hstack([cam_frame, right])
            cv2.imshow(win, combined)

            key = cv2.waitKey(1) & 0xFF
            if key == ord('q') or key == 27:
                self._running = False
                break

        cv2.destroyAllWindows()

    # ── Yüz tespiti (arka plan thread) ───────────────────────────────────────

    def _detect_loop(self) -> None:
        while self._running:
            if self._cap_cam is None or not self._cap_cam.isOpened():
                time.sleep(0.1)
                continue
            ret, frame = self._cap_cam.read()
            if not ret:
                time.sleep(0.05)
                continue
            frame = cv2.flip(frame, 1)
            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self._detector.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
            )
            with self._detect_lock:
                self._face_found_flag = len(faces) > 0
                self._faces_rects     = list(faces) if len(faces) > 0 else []
            time.sleep(0.1)  # tespiti 10 FPS yap, görüntü akışını yavaşlatma

    def _load_detector(self):
        path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        d = cv2.CascadeClassifier(path)
        if d.empty():
            raise RuntimeError("Yüz dedektörü yüklenemedi.")
        return d

    # ── Video yönetimi ────────────────────────────────────────────────────────

    def _open_next_video(self) -> None:
        self._release_video()
        if not self._videos:
            log.warning("Video listesi boş.")
            return
        path = self._videos[self._video_index % len(self._videos)]
        self._video_index += 1
        self._cap_vid = cv2.VideoCapture(path)
        if not self._cap_vid.isOpened():
            log.error(f"Video açılamadı: {path}")
            self._cap_vid = None
        else:
            log.info(f"Video: {os.path.basename(path)}")

    def _release_video(self) -> None:
        if self._cap_vid:
            self._cap_vid.release()
            self._cap_vid = None

    def _get_video_frame(self, h: int, w: int) -> np.ndarray:
        if self._cap_vid is None or not self._cap_vid.isOpened():
            return self._black(h, w)
        ret, frame = self._cap_vid.read()
        if not ret:
            self._cap_vid.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self._cap_vid.read()
            if not ret:
                return self._black(h, w)
        return cv2.resize(frame, (w, h))

    # ── Overlay yardımcıları ──────────────────────────────────────────────────

    @staticmethod
    def _black(h: int, w: int) -> np.ndarray:
        return np.zeros((h, w, 3), dtype=np.uint8)

    @staticmethod
    def _draw_countdown(frame, remaining: float) -> None:
        h, w = frame.shape[:2]
        text  = f"{remaining:.1f}"
        scale = 4.0
        thick = 6
        font  = cv2.FONT_HERSHEY_SIMPLEX
        (tw, th), _ = cv2.getTextSize(text, font, scale, thick)
        x = (w - tw) // 2
        y = (h + th) // 2
        cv2.putText(frame, text, (x+3, y+3), font, scale, (0, 0, 0), thick + 4)
        cv2.putText(frame, text, (x, y),     font, scale, (0, 165, 255), thick)

    @staticmethod
    def _draw_status(frame, face_found: bool) -> None:
        text  = "EKRANDA" if face_found else "EKRANDA DEGIL"
        color = (0, 220, 0) if face_found else (0, 100, 255)
        cv2.putText(frame, text, (16, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 0), 4)
        cv2.putText(frame, text, (16, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.9, color,     2)