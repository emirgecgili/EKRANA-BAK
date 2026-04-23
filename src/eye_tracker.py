"""
eye_tracker.py — FaceTime kamerası ile yüz/göz tespiti
"""

import threading
import time
import cv2
from src.utils import get_logger

log = get_logger("eye_tracker")


class EyeTracker:
    """
    Arka planda çalışan kamera + yüz dedektörü.
    Durum değişikliklerini callback ile bildirir:
        on_face_lost()   → yüz ekrandan kayboldu
        on_face_found()  → yüz tekrar göründü
    """

    def __init__(self, settings: dict):
        self.threshold: float = settings.get("face_missing_threshold", 1.5)
        self.interval: float = settings.get("check_interval", 0.05)
        self.show_preview: bool = settings.get("show_camera_preview", False)

        self.on_face_lost = None
        self.on_face_found = None

        self._running = False
        self._thread: threading.Thread | None = None
        self._cap: cv2.VideoCapture | None = None
        self._detector = self._load_detector()

        self._face_present = True
        self._face_last_seen = time.time()
        self._lost_notified = False

    # ── public API ────────────────────────────────────────────────────────────

    def start(self) -> bool:
        """Takibi başlat. Kamera açılamazsa False döner."""
        if self._running:
            return True
        self._cap = cv2.VideoCapture(0)
        if not self._cap.isOpened():
            log.error("Kamera açılamadı.")
            return False
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self._running = True
        self._face_last_seen = time.time()
        self._lost_notified = False
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        log.info("Göz takibi başladı.")
        return True

    def stop(self) -> None:
        """Takibi durdur."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        if self._cap:
            self._cap.release()
            self._cap = None
        cv2.destroyAllWindows()
        log.info("Göz takibi durduruldu.")

    def update_settings(self, settings: dict) -> None:
        self.threshold = settings.get("face_missing_threshold", self.threshold)
        self.interval = settings.get("check_interval", self.interval)
        self.show_preview = settings.get("show_camera_preview", self.show_preview)

    @property
    def is_running(self) -> bool:
        return self._running

    # ── internal ──────────────────────────────────────────────────────────────

    def _load_detector(self):
        path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        d = cv2.CascadeClassifier(path)
        if d.empty():
            raise RuntimeError("Yüz dedektörü yüklenemedi.")
        return d

    def _detect(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self._detector.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80)
        )
        return len(faces) > 0, faces

    def _loop(self) -> None:
        while self._running:
            if self._cap is None or not self._cap.isOpened():
                break

            ret, frame = self._cap.read()
            if not ret:
                time.sleep(self.interval)
                continue

            frame = cv2.flip(frame, 1)
            face_found, faces = self._detect(frame)
            now = time.time()

            if face_found:
                self._face_last_seen = now
                if not self._face_present:
                    self._face_present = True
                    self._lost_notified = False
                    log.debug("Yüz bulundu.")
                    if self.on_face_found:
                        self.on_face_found()
            else:
                elapsed = now - self._face_last_seen
                if elapsed >= self.threshold and not self._lost_notified:
                    self._face_present = False
                    self._lost_notified = True
                    log.debug(f"Yüz {elapsed:.1f}s süredir yok.")
                    if self.on_face_lost:
                        self.on_face_lost()

            if self.show_preview:
                self._draw_preview(frame, face_found, faces)

            time.sleep(self.interval)

    def _draw_preview(self, frame, face_found, faces) -> None:
        for (x, y, w, h) in faces:
            color = (0, 200, 0) if face_found else (0, 100, 255)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        status = "EKRANDA" if face_found else "YOK"
        color = (0, 200, 0) if face_found else (0, 80, 255)
        cv2.putText(frame, status, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        small = cv2.resize(frame, (320, 240))
        cv2.imshow("Goz Takip - Onizleme", small)
        cv2.waitKey(1)