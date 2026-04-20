"""Nagrywanie wideo z kamery (Pi Camera przez picamera2, USB przez OpenCV)."""

import csv
import logging
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

_log = logging.getLogger(__name__)

try:
    from picamera2 import Picamera2
    from picamera2.encoders import H264Encoder
    from picamera2.outputs import FfmpegOutput
    HAS_PICAMERA2 = True
except ImportError:
    HAS_PICAMERA2 = False


class CameraRecorder(threading.Thread):
    def __init__(self, width: int, height: int, fps: int,
                 video_dir: Path, index_path: Path,
                 segment_seconds: int, stop_event: threading.Event):
        super().__init__(daemon=True, name="CameraRecorder")
        self.width = width
        self.height = height
        self.fps = fps
        self.video_dir = Path(video_dir)
        self.index_path = Path(index_path)
        self.segment_seconds = segment_seconds
        self.stop_event = stop_event
        self.segments_written = 0

    def run(self):
        try:
            self.video_dir.mkdir(parents=True, exist_ok=True)
            if HAS_PICAMERA2:
                self._run_picamera2()
            else:
                _log.warning("picamera2 niedostępne - próbuję OpenCV")
                self._run_opencv()
        except Exception:
            _log.exception("CameraRecorder zakończony błędem")
            self.stop_event.set()

    def _run_picamera2(self):
        picam = Picamera2()
        # RGB888 dla podglądu + H264 dla nagrywania; fps przez frame_duration
        frame_us = int(1_000_000 / self.fps)
        video_cfg = picam.create_video_configuration(
            main={"size": (self.width, self.height), "format": "RGB888"},
            controls={"FrameDurationLimits": (frame_us, frame_us)},
        )
        picam.configure(video_cfg)
        picam.start()

        with open(self.index_path, "w", newline="", buffering=1) as idx_f:
            writer = csv.writer(idx_f)
            writer.writerow(["segment_start_utc", "segment_end_utc", "file"])
            try:
                while not self.stop_event.is_set():
                    start_ts = datetime.now(timezone.utc)
                    fname = f"video_{start_ts.strftime('%Y%m%d_%H%M%S')}.mp4"
                    fpath = self.video_dir / fname
                    encoder = H264Encoder(bitrate=10_000_000)
                    output = FfmpegOutput(str(fpath))

                    picam.start_recording(encoder, output)
                    t_end = time.monotonic() + self.segment_seconds
                    while not self.stop_event.is_set() and time.monotonic() < t_end:
                        time.sleep(0.5)
                    picam.stop_recording()

                    end_ts = datetime.now(timezone.utc)
                    writer.writerow([start_ts.isoformat(), end_ts.isoformat(), fname])
                    self.segments_written += 1
            finally:
                picam.stop()
                picam.close()

    def _run_opencv(self):
        import cv2  # lazy import - nie wymagamy go jeśli picamera2 działa

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            raise RuntimeError("Nie udało się otworzyć kamery (cv2.VideoCapture(0))")
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap.set(cv2.CAP_PROP_FPS, self.fps)
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")

        with open(self.index_path, "w", newline="", buffering=1) as idx_f:
            writer = csv.writer(idx_f)
            writer.writerow(["segment_start_utc", "segment_end_utc", "file"])
            try:
                while not self.stop_event.is_set():
                    start_ts = datetime.now(timezone.utc)
                    fname = f"video_{start_ts.strftime('%Y%m%d_%H%M%S')}.mp4"
                    fpath = self.video_dir / fname
                    out = cv2.VideoWriter(str(fpath), fourcc, float(self.fps),
                                          (self.width, self.height))
                    t_end = time.monotonic() + self.segment_seconds
                    while not self.stop_event.is_set() and time.monotonic() < t_end:
                        ret, frame = cap.read()
                        if ret:
                            out.write(frame)
                    out.release()
                    end_ts = datetime.now(timezone.utc)
                    writer.writerow([start_ts.isoformat(), end_ts.isoformat(), fname])
                    self.segments_written += 1
            finally:
                cap.release()
