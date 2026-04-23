import sys, os
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import cv2
import time
import threading
import subprocess
import numpy as np
from src.utils import load_settings, scan_video_folder, get_logger

log = get_logger("window")

_face_det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
_eye_det  = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")

def detect_eyes(gray):
    faces = _face_det.detectMultiScale(gray, 1.05, 4, minSize=(60,60))
    eyes  = []
    for (fx, fy, fw, fh) in faces:
        roi  = gray[fy:fy+fh//2, fx:fx+fw]
        dets = _eye_det.detectMultiScale(roi, 1.1, 5, minSize=(20,20))
        for (ex, ey, ew, eh) in dets:
            eyes.append((fx+ex+ew//2, fy+ey+eh//2, ew//2))
    return len(eyes) > 0, eyes

def main():
    settings  = load_settings()
    threshold = settings.get("face_missing_threshold", 3.0)
    folder    = settings.get("video_folder", "~/Movies/GozTakip")
    videos    = scan_video_folder(folder)

    cap_cam = cv2.VideoCapture(0)
    if not cap_cam.isOpened():
        print("HATA: Kamera açılamadı!")
        return
    cap_cam.set(cv2.CAP_PROP_FRAME_WIDTH,  1280)
    cap_cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    cam_w = int(cap_cam.get(cv2.CAP_PROP_FRAME_WIDTH))
    cam_h = int(cap_cam.get(cv2.CAP_PROP_FRAME_HEIGHT))

    cap_vid        = None
    vid_index      = 0
    show_video     = False
    face_last_seen = time.time()
    lost_notified  = False
    face_present   = True
    audio_proc     = None

    latest_frame  = [None]
    detect_result = {"found": True, "eyes": []}
    frame_lock    = threading.Lock()
    result_lock   = threading.Lock()

    def detect_loop():
        while True:
            with frame_lock:
                frame = latest_frame[0]
            if frame is None:
                time.sleep(0.04)
                continue
            gray  = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            gray  = cv2.equalizeHist(gray)
            found, eyes = detect_eyes(gray)
            with result_lock:
                detect_result["found"] = found
                detect_result["eyes"]  = eyes
            time.sleep(0.06)

    threading.Thread(target=detect_loop, daemon=True).start()

    split_ratio  = 0.0
    split_target = 0.0
    ANIM_SPEED   = 0.08

    win = "EKRANA BAK"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.setWindowProperty(win, cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    def start_video(path):
        nonlocal cap_vid, audio_proc
        if cap_vid: cap_vid.release()
        if audio_proc: audio_proc.terminate()
        cap_vid    = cv2.VideoCapture(path)
        audio_proc = subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def stop_video():
        nonlocal cap_vid, audio_proc
        if cap_vid: cap_vid.release(); cap_vid = None
        if audio_proc: audio_proc.terminate(); audio_proc = None

    while True:
        ret, cam_frame = cap_cam.read()
        if not ret:
            time.sleep(0.03)
            continue
        cam_frame = cv2.flip(cam_frame, 1)

        with frame_lock:
            latest_frame[0] = cam_frame.copy()
        with result_lock:
            eyes_found = detect_result["found"]
            eyes       = detect_result["eyes"]

        now = time.time()

        if eyes_found:
            face_last_seen = now
            if not face_present:
                face_present  = True
                lost_notified = False
                show_video    = False
                split_target  = 0.0
                stop_video()
        else:
            elapsed = now - face_last_seen
            if elapsed >= threshold and not lost_notified:
                face_present  = False
                lost_notified = True
                show_video    = True
                split_target  = 1.0
                if videos:
                    start_video(videos[vid_index % len(videos)])
                    vid_index = (vid_index + 1) % len(videos)

        # Animasyon
        if split_ratio < split_target:
            split_ratio = min(split_ratio + ANIM_SPEED, split_target)
        elif split_ratio > split_target:
            split_ratio = max(split_ratio - ANIM_SPEED, split_target)

        # Kamera paneli
        cam_panel = cam_frame.copy()
        for (cx, cy, r) in eyes:
            cv2.circle(cam_panel, (cx, cy), r, (0, 220, 0), 2)
            cv2.circle(cam_panel, (cx, cy), 3, (0, 255, 0), -1)

        if not face_present:
            pass
        elif not eyes_found:
            remaining = max(0.0, threshold - (now - face_last_seen))
            text = f"{remaining:.1f}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            sc, th = 5.0, 8
            (tw, tth), _ = cv2.getTextSize(text, font, sc, th)
            x0 = (cam_w - tw) // 2
            y0 = (cam_h + tth) // 2
            cv2.putText(cam_panel, text, (x0+4, y0+4), font, sc, (0,0,0),     th+6)
            cv2.putText(cam_panel, text, (x0, y0),     font, sc, (0,165,255), th)

        label = "GOZ ALGILANDI" if eyes_found else "GOZ ALGILANMIYOR"
        color = (0, 220, 0)     if eyes_found else (0, 80, 255)
        cv2.putText(cam_panel, label, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, (0,0,0), 5)
        cv2.putText(cam_panel, label, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.1, color,   2)

        # Kanvas
        left_w  = int(cam_w * (1.0 - split_ratio * 0.5))
        right_w = cam_w - left_w
        cam_resized = cv2.resize(cam_panel, (left_w, cam_h))

        if split_ratio > 0.01 and show_video and cap_vid and cap_vid.isOpened():
            ret2, vframe = cap_vid.read()
            if not ret2:
                cap_vid.set(cv2.CAP_PROP_POS_FRAMES, 0)
                if audio_proc: audio_proc.terminate()
                audio_proc = subprocess.Popen(["afplay", videos[(vid_index-1) % len(videos)]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                ret2, vframe = cap_vid.read()
            right = cv2.resize(vframe, (right_w, cam_h)) if (ret2 and right_w > 0) else np.zeros((cam_h, max(right_w,1), 3), np.uint8)
        else:
            right = np.zeros((cam_h, max(right_w,1), 3), np.uint8)

        canvas = np.hstack([cam_resized, right]) if right_w > 0 else cam_resized
        cv2.imshow(win, canvas)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            break

    stop_video()
    cap_cam.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
