from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent / "logs"

# LD06_PB LiDAR (fabryczny adapter USB-UART CH340 -> /dev/ttyUSB0)
LIDAR_PORT = "/dev/ttyUSB0"
LIDAR_BAUD = 230400

# Waveshare LC29H GPS/DR/RTK HAT (UART na GPIO 14/15)
# Domyślnie LC29H działa na 115200 bodach.
# Jeżeli HAT ma przełącznik na USB (np. wbudowany CP210x), można użyć /dev/ttyACM0.
GPS_PORT = "/dev/ttyS0"
GPS_BAUD = 115200

# Kamera (Pi Camera Module v2/v3 przez CSI -> picamera2, USB -> OpenCV fallback)
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
VIDEO_SEGMENT_SECONDS = 60  # nowy plik co 60 s żeby łatwiej było przeglądać

SESSION_NAME_FORMAT = "%Y%m%d_%H%M%S"
