"""Czytnik GPS dla Waveshare LC29H HAT (Quectel LC29H, NMEA 0183)."""

import csv
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import serial

try:
    import pynmea2
    HAS_PYNMEA2 = True
except ImportError:
    HAS_PYNMEA2 = False

_log = logging.getLogger(__name__)


class GPSReader(threading.Thread):
    def __init__(self, port: str, baud: int, log_path: Path, raw_path: Path,
                 stop_event: threading.Event):
        super().__init__(daemon=True, name="GPSReader")
        self.port = port
        self.baud = baud
        self.log_path = Path(log_path)
        self.raw_path = Path(raw_path)
        self.stop_event = stop_event
        self.sentences_logged = 0

    def run(self):
        try:
            self._run_inner()
        except Exception:
            _log.exception("GPSReader zakończony błędem")
            self.stop_event.set()

    def _run_inner(self):
        _log.info("Otwieram GPS %s @ %d", self.port, self.baud)
        if not HAS_PYNMEA2:
            _log.warning("pynmea2 niezainstalowany - parsowanie wyłączone, zapisuję tylko surowe NMEA")

        with serial.Serial(self.port, self.baud, timeout=1) as ser, \
                open(self.log_path, "w", newline="", buffering=1) as f, \
                open(self.raw_path, "w", buffering=1) as raw_f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp_utc", "sentence_type",
                "lat", "lon", "alt_m",
                "speed_knots", "course_deg",
                "fix_quality", "num_sats", "hdop",
                "gps_time",
            ])

            last_flush = time.monotonic()
            while not self.stop_event.is_set():
                try:
                    raw = ser.readline()
                except serial.SerialException:
                    _log.exception("Błąd portu GPS")
                    break
                if not raw:
                    continue
                try:
                    line = raw.decode("ascii", errors="replace").strip()
                except Exception:
                    continue
                if not line.startswith("$"):
                    continue

                ts = datetime.now(timezone.utc).isoformat()
                raw_f.write(f"{ts},{line}\n")

                if HAS_PYNMEA2:
                    try:
                        msg = pynmea2.parse(line)
                    except pynmea2.ParseError:
                        continue
                    self._log_parsed(writer, ts, msg)
                    self.sentences_logged += 1

                if time.monotonic() - last_flush > 1.0:
                    f.flush()
                    raw_f.flush()
                    last_flush = time.monotonic()

    @staticmethod
    def _getattr_or_none(msg, name):
        try:
            value = getattr(msg, name, None)
        except Exception:
            return None
        return value if value != "" else None

    def _log_parsed(self, writer, ts: str, msg):
        row = [
            ts,
            type(msg).__name__,
            self._getattr_or_none(msg, "latitude"),
            self._getattr_or_none(msg, "longitude"),
            self._getattr_or_none(msg, "altitude"),
            self._getattr_or_none(msg, "spd_over_grnd"),
            self._getattr_or_none(msg, "true_course"),
            self._getattr_or_none(msg, "gps_qual"),
            self._getattr_or_none(msg, "num_sats"),
            self._getattr_or_none(msg, "horizontal_dil"),
            str(self._getattr_or_none(msg, "timestamp") or ""),
        ]
        writer.writerow(row)
