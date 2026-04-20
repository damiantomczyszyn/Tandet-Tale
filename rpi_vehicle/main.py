"""Zbieranie danych z czujników dla przyszłego autonomicznego pojazdu na RPi 4B.

Uruchamianie:
    python3 main.py

Konfiguracja portów i parametrów: patrz config.py
Setup sprzętu: patrz komentarz na końcu tego pliku.
"""

import json
import logging
import platform
import signal
import socket
import sys
import threading
import time
from datetime import datetime, timezone

import config
from sensors.camera import CameraRecorder
from sensors.gps import GPSReader
from sensors.lidar import LidarReader


def _setup_logging(session_dir):
    log_path = session_dir / "session.log"
    fmt = "%(asctime)s %(levelname)s [%(threadName)s] %(name)s: %(message)s"
    handlers = [
        logging.FileHandler(log_path, mode="w", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ]
    logging.basicConfig(level=logging.INFO, format=fmt, handlers=handlers)


def _dump_metadata(session_dir, cfg):
    meta = {
        "session_start_utc": datetime.now(timezone.utc).isoformat(),
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "python": sys.version,
        "config": {
            "lidar_port": cfg.LIDAR_PORT,
            "lidar_baud": cfg.LIDAR_BAUD,
            "gps_port": cfg.GPS_PORT,
            "gps_baud": cfg.GPS_BAUD,
            "camera": {
                "width": cfg.CAMERA_WIDTH,
                "height": cfg.CAMERA_HEIGHT,
                "fps": cfg.CAMERA_FPS,
                "segment_seconds": cfg.VIDEO_SEGMENT_SECONDS,
            },
        },
    }
    with open(session_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


def main():
    session_id = datetime.now().strftime(config.SESSION_NAME_FORMAT)
    session_dir = config.LOG_DIR / session_id
    (session_dir / "video").mkdir(parents=True, exist_ok=True)

    _setup_logging(session_dir)
    _dump_metadata(session_dir, config)
    log = logging.getLogger("main")
    log.info("Sesja: %s", session_dir)

    stop_event = threading.Event()

    def handle_signal(signum, _frame):
        log.info("Sygnał %s - zatrzymywanie...", signal.Signals(signum).name)
        stop_event.set()

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    threads = [
        LidarReader(
            port=config.LIDAR_PORT,
            baud=config.LIDAR_BAUD,
            log_path=session_dir / "lidar.csv",
            stop_event=stop_event,
        ),
        GPSReader(
            port=config.GPS_PORT,
            baud=config.GPS_BAUD,
            log_path=session_dir / "gps.csv",
            raw_path=session_dir / "gps_raw.nmea",
            stop_event=stop_event,
        ),
        CameraRecorder(
            width=config.CAMERA_WIDTH,
            height=config.CAMERA_HEIGHT,
            fps=config.CAMERA_FPS,
            video_dir=session_dir / "video",
            index_path=session_dir / "video_index.csv",
            segment_seconds=config.VIDEO_SEGMENT_SECONDS,
            stop_event=stop_event,
        ),
    ]

    for t in threads:
        t.start()
        log.info("Uruchomiono wątek: %s", t.name)

    try:
        last_report = time.monotonic()
        while not stop_event.is_set():
            time.sleep(0.5)
            if time.monotonic() - last_report >= 10.0:
                lidar, gps, cam = threads
                log.info(
                    "Status: lidar_points=%d, gps_sentences=%d, video_segments=%d",
                    lidar.points_logged, gps.sentences_logged, cam.segments_written,
                )
                last_report = time.monotonic()
                # Jeżeli jakiś wątek padł, zatrzymaj całość
                for t in threads:
                    if not t.is_alive():
                        log.error("Wątek %s nie żyje - kończę sesję", t.name)
                        stop_event.set()
    except KeyboardInterrupt:
        stop_event.set()

    log.info("Czekam na zakończenie wątków...")
    for t in threads:
        t.join(timeout=15)
        log.info("Zakończono: %s (alive=%s)", t.name, t.is_alive())
    log.info("Sesja zakończona: %s", session_dir)


if __name__ == "__main__":
    main()


# ============================================================
# SETUP SPRZĘTOWY (Raspberry Pi 4B, Raspberry Pi OS Bookworm):
# ============================================================
#
# 1. Zależności systemowe:
#    sudo apt update
#    sudo apt install -y python3-pip python3-serial python3-picamera2 \
#                        python3-opencv ffmpeg
#    pip3 install --break-system-packages pynmea2
#    # lub użyj virtualenv z --system-site-packages (picamera2 jest systemowe)
#
# 2. UART dla HAT GPS LC29H (GPIO 14/15):
#    sudo raspi-config
#       -> Interface Options -> Serial Port
#          Login shell over serial: NO
#          Serial hardware enabled: YES
#    # W /boot/firmware/config.txt dodaj/upewnij się:
#    #   enable_uart=1
#    #   dtoverlay=disable-bt          (zwalnia główny UART z Bluetooth)
#    # Po reboocie GPS dostępny jako /dev/ttyS0 (lub /dev/ttyAMA0).
#
# 3. LiDAR LD06_PB przez USB-UART (CH340):
#    Podłącz adapter do USB. Sprawdź:  ls /dev/ttyUSB*
#    Dodaj użytkownika do grupy dialout:
#       sudo usermod -aG dialout $USER  (re-login)
#
# 4. Kamera:
#    Pi Camera Module -> włącz w raspi-config / automatycznie w Bookworm.
#    Test: libcamera-hello
#    USB webcam -> kod wykryje brak picamera2 i użyje OpenCV z /dev/video0.
#
# 5. Uruchomienie:
#    cd rpi_vehicle
#    python3 main.py
#    # Ctrl+C kończy sesję cleanly.
#
# 6. Wyniki - katalog logs/<YYYYMMDD_HHMMSS>/ :
#      lidar.csv          - punkt po punkcie (kąt/odległość/intensywność)
#      gps.csv            - sparsowane NMEA (lat/lon/alt/fix/...)
#      gps_raw.nmea       - surowe ramki NMEA z timestampem hosta
#      video/*.mp4        - nagranie z kamery (segmenty co VIDEO_SEGMENT_SECONDS)
#      video_index.csv    - mapa plik->przedział czasu
#      session.log        - log aplikacji
#      metadata.json      - parametry sesji
#
# 7. RTK (opcjonalnie, do dalszych etapów):
#    LC29H sam zgłasza fix w NMEA; pole GPGGA.fix_quality = 4 oznacza RTK fixed,
#    5 = RTK float. Żeby to osiągnąć, wyślij na port HAT poprawki RTCM3 z NTRIP
#    (np. przez skrypt ntripclient piszący na /dev/ttyS0). Ten program już to
#    zaloguje - nie trzeba go modyfikować.
