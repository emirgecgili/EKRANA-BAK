import sys, os
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import subprocess
import rumps

VENV_PYTHON = os.path.join(ROOT, "venv", "bin", "python3")
WINDOW_PY   = os.path.join(ROOT, "window.py")

class GozTakipApp(rumps.App):
    def __init__(self):
        super().__init__(name="Göz Takip", title="👁", quit_button=None)
        self._proc = None
        self.menu = [
            rumps.MenuItem("▶  Takibi Başlat", callback=self._toggle),
            None,
            rumps.MenuItem("📂  Video Klasörünü Aç", callback=self._open_folder),
            None,
            rumps.MenuItem("❌  Çıkış", callback=self._quit),
        ]
        self._toggle_item = self.menu["▶  Takibi Başlat"]

    def _toggle(self, _):
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()
            self._proc = None
            self._toggle_item.title = "▶  Takibi Başlat"
            self.title = "👁"
        else:
            self._proc = subprocess.Popen([VENV_PYTHON, WINDOW_PY])
            self._toggle_item.title = "⏹  Durdur"
            self.title = "👁‍🗨"

    def _open_folder(self, _):
        import json, pathlib
        cfg = pathlib.Path(ROOT) / "config" / "settings.json"
        folder = "~/Movies/GozTakip"
        if cfg.exists():
            folder = json.loads(cfg.read_text()).get("video_folder", folder)
        folder = os.path.expanduser(folder)
        os.makedirs(folder, exist_ok=True)
        os.system(f'open "{folder}"')

    def _quit(self, _):
        if self._proc:
            self._proc.terminate()
        rumps.quit_application()

if __name__ == "__main__":
    GozTakipApp().run()
