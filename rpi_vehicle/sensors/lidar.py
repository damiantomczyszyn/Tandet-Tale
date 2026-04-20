"""Czytnik LiDAR LD06_PB v2.7.

Format ramki (47 bajtów, 230400 bodów):
    [0]     0x54                 - start
    [1]     0x2C                 - ver+len (12 punktów)
    [2:4]   speed (uint16 LE)    - prędkość obrotowa [stopnie/s]
    [4:6]   start_angle (LE)     - kąt początkowy [0.01 stopnia]
    [6:42]  12 x (distance[2] + intensity[1])  - pomiary (distance w mm, LE)
    [42:44] end_angle (LE)       - kąt końcowy [0.01 stopnia]
    [44:46] timestamp (LE)       - znacznik z LiDARu [ms], zawija się na 30000
    [46]    CRC8
"""

import csv
import logging
import struct
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import serial

_log = logging.getLogger(__name__)

PACKET_START = 0x54
PACKET_VER_LEN = 0x2C
PACKET_SIZE = 47
POINTS_PER_PACKET = 12


class LidarReader(threading.Thread):
    def __init__(self, port: str, baud: int, log_path: Path,
                 stop_event: threading.Event):
        super().__init__(daemon=True, name="LidarReader")
        self.port = port
        self.baud = baud
        self.log_path = Path(log_path)
        self.stop_event = stop_event
        self.points_logged = 0

    def run(self):
        try:
            self._run_inner()
        except Exception:
            _log.exception("LidarReader zakończony błędem")
            self.stop_event.set()

    def _run_inner(self):
        _log.info("Otwieram LiDAR %s @ %d", self.port, self.baud)
        with serial.Serial(self.port, self.baud, timeout=1) as ser, \
                open(self.log_path, "w", newline="", buffering=1) as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp_utc", "packet_ts_ms", "speed_dps",
                "angle_deg", "distance_mm", "intensity",
            ])
            buffer = bytearray()
            last_flush = time.monotonic()
            while not self.stop_event.is_set():
                chunk = ser.read(128)
                if chunk:
                    buffer.extend(chunk)
                    self._drain_packets(buffer, writer)
                if time.monotonic() - last_flush > 1.0:
                    f.flush()
                    last_flush = time.monotonic()

    def _drain_packets(self, buffer: bytearray, writer: csv.writer):
        while len(buffer) >= PACKET_SIZE:
            if buffer[0] != PACKET_START or buffer[1] != PACKET_VER_LEN:
                # resync: znajdź następny kandydat na start
                try:
                    idx = buffer.index(PACKET_START, 1)
                    del buffer[:idx]
                except ValueError:
                    buffer.clear()
                continue
            packet = bytes(buffer[:PACKET_SIZE])
            del buffer[:PACKET_SIZE]
            self._parse_and_log(packet, writer)

    def _parse_and_log(self, packet: bytes, writer: csv.writer):
        ts = datetime.now(timezone.utc).isoformat()
        speed = struct.unpack_from("<H", packet, 2)[0]
        start_angle = struct.unpack_from("<H", packet, 4)[0] / 100.0
        end_angle = struct.unpack_from("<H", packet, 42)[0] / 100.0
        packet_ts = struct.unpack_from("<H", packet, 44)[0]

        span = end_angle - start_angle
        if span < 0:
            span += 360.0
        step = span / (POINTS_PER_PACKET - 1) if POINTS_PER_PACKET > 1 else 0.0

        for i in range(POINTS_PER_PACKET):
            off = 6 + i * 3
            distance = struct.unpack_from("<H", packet, off)[0]
            intensity = packet[off + 2]
            angle = (start_angle + i * step) % 360.0
            writer.writerow([
                ts, packet_ts, speed,
                f"{angle:.2f}", distance, intensity,
            ])
            self.points_logged += 1
