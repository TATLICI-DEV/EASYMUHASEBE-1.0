"""
run.py  -  Muhasebe Beta EXE Girisi
Bu dosya PyInstaller tarafindan paketlenir.
Mevcut kodlara (main.py, pdf_parser.py vb.) DOKUNULMAMISTIR.
"""
import sys
import os
import threading
import time
import webbrowser
import traceback
import ctypes

# ---------------------------------------------------------------
# Hata/Debug Loglama ve Pencere Islemleri
# ---------------------------------------------------------------
if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DEBUG_LOG = os.path.join(BASE_DIR, "debug_log.txt")

def debug_write(msg: str):
    try:
        with open(DEBUG_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
            f.flush()
    except Exception:
        pass

def _show_msgbox(text: str):
    try:
        ctypes.windll.user32.MessageBoxW(0, text, "Muhasebe Beta - Bilgi/Hata", 0x10)
    except Exception:
        pass

debug_write("--- UYGULAMA BASLATILDI ---")

try:
    LOG_FILE = os.path.join(BASE_DIR, "log.txt")
    debug_write(f"BASE_DIR: {BASE_DIR}")
    debug_write(f"LOG_FILE: {LOG_FILE}")

    # --noconsole modunda stdout/stderr yoktur -> log dosyasina yonlendir
    if getattr(sys, "frozen", False):
        try:
            _log_f = open(LOG_FILE, "a", encoding="utf-8", buffering=1)
            sys.stdout = _log_f
            sys.stderr = _log_f
            debug_write("stdout ve stderr log dosyasina yonlendirildi.")
        except Exception as e:
            debug_write(f"stdout/stderr yonlendirme hatasi: {e}")

    # Calisma dizinini ata
    os.chdir(BASE_DIR)
    debug_write("Calisma dizini degistirildi.")
except Exception as e:
    debug_write(f"Erken ayar hatasi: {e}\n{traceback.format_exc()}")
    _show_msgbox(f"Erken ayar hatasi:\n{e}\n\n{traceback.format_exc()}")

# ---------------------------------------------------------------
# Gerekli klasorler
# ---------------------------------------------------------------
try:
    for _d in ("uploads", "outputs", "static"):
        os.makedirs(os.path.join(BASE_DIR, _d), exist_ok=True)
    debug_write("Gerekli dizinler kontrol edildi/olusturuldu.")
except Exception as e:
    debug_write(f"Dizin olusturma hatasi: {e}")

# ---------------------------------------------------------------
# PyInstaller: _MEIPASS icindeki static/ dosyalarini kopyala
# ---------------------------------------------------------------
if getattr(sys, "frozen", False):
    try:
        import shutil as _shutil
        _meipass = getattr(sys, "_MEIPASS", None)
        debug_write(f"_MEIPASS dizini: {_meipass}")
        if _meipass:
            _src = os.path.join(_meipass, "static")
            _dst = os.path.join(BASE_DIR, "static")
            debug_write(f"Kopyalama kaynagi: {_src}, Hedef: {_dst}")
            if os.path.isdir(_src):
                for _item in os.listdir(_src):
                    _s = os.path.join(_src, _item)
                    _d2 = os.path.join(_dst, _item)
                    if not os.path.exists(_d2):
                        _shutil.copy2(_s, _d2)
                        debug_write(f"Kopyalandi: {_item}")
                    else:
                        debug_write(f"Zaten mevcut (kopyalanmadi): {_item}")
    except Exception as e:
        debug_write(f"Statik dosya kopyalama hatasi: {e}\n{traceback.format_exc()}")

# ---------------------------------------------------------------
# Hata loglama
# ---------------------------------------------------------------
def log_error(msg: str):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
            f.flush()
    except Exception:
        pass

def global_exception_handler(exc_type, exc_value, exc_tb):
    err = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    log_error(f"YAKALANMAMIS HATA:\n{err}")
    debug_write(f"YAKALANMAMIS HATA:\n{err}")
    if getattr(sys, "frozen", False):
        _show_msgbox(f"Beklenmedik hata:\n{exc_value}\n\nDetay: {LOG_FILE}")

sys.excepthook = global_exception_handler

# ---------------------------------------------------------------
# Tarayici - sunucu hazir olunca ac
# ---------------------------------------------------------------
HOST = "127.0.0.1"
PORT = 8000
URL  = f"http://{HOST}:{PORT}"

def open_browser():
    debug_write("Tarayici izleme isi basladi.")
    import urllib.request
    for i in range(40):          # max 20 saniye bekle
        time.sleep(0.5)
        try:
            urllib.request.urlopen(f"http://{HOST}:{PORT}/", timeout=1)
            debug_write(f"Sunucuya erisildi ({i*0.5}. sn). Tarayici aciliyor...")
            webbrowser.open(URL)
            return
        except Exception:
            continue
    # Yine de dene
    try:
        debug_write("Sunucuya normal surede erisilemedi, yine de tarayici aciliyor...")
        webbrowser.open(URL)
    except Exception as e:
        log_error(f"Tarayici acilamadi: {e}")
        debug_write(f"Tarayici acilamadi hatasi: {e}")

threading.Thread(target=open_browser, daemon=True).start()

# ---------------------------------------------------------------
# FastAPI'yi baslat
# ---------------------------------------------------------------
try:
    os.chdir(BASE_DIR)
    debug_write("Uvicorn baslatilmadan once calisma dizini dogrulandi.")
    debug_write("Main modulu import ediliyor...")
    import main
    debug_write("Main modulu import edildi. Uvicorn baslatiliyor...")
    uvicorn_run_params = {
        "app": main.app,
        "host": HOST,
        "port": PORT,
        "log_config": None
    }
    debug_write(f"Uvicorn parametreleri: {uvicorn_run_params}")
    import uvicorn
    uvicorn.run(**uvicorn_run_params)
    debug_write("Uvicorn sonlandi.")
except Exception as e:
    err_str = traceback.format_exc()
    log_error(f"SUNUCU BASLATILAMADI:\n{err_str}")
    debug_write(f"Sunucu baslatma hatasi: {e}\n{err_str}")
    _show_msgbox(f"Sunucu baslatılamadı.\n\nDetay: {LOG_FILE}\nHata: {e}")
