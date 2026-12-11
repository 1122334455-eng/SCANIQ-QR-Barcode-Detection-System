
import sys
import time
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import cv2
import numpy as np

from src.qr.qr_detector import QRCodeDetector
from src.barcode.barcode_detector import BarcodeDetector
from src.utils.audio_alert import AudioAlert
from src.utils.csv_logger import CSVLogger


class UnifiedWebcamScanner:

    def __init__(self, camera_index=0):

        self.camera_index = camera_index

        # Detection engines
        self.qr_detector = QRCodeDetector()
        self.barcode_detector = BarcodeDetector()

        # Audio alert system
        self.audio_alert = AudioAlert(enabled=True)

        # CSV detection history
        csv_path = (
            PROJECT_ROOT
            / "output"
            / "history"
            / "detection_history.csv"
        )
        self.csv_logger = CSVLogger(str(csv_path))

        # Detection history
        self.detection_history = {}
        self.recent_results = {}

        # Prevent repeated alerts and CSV records
        self.active_codes = {}
        self.code_rearm_seconds = 3.0

        # Visual confirmation
        self.last_scan_flash = 0
        self.last_scan_label = ""

        # Display settings
        self.preview_width = 800
        self.preview_height = 450
        self.panel_width = 360

        self.max_panel_records = 7
        self.recent_display_seconds = 5

        self.output_dir = PROJECT_ROOT / "output" / "images"
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.window_name = (
            "Professional Unified QR + Barcode Scanner"
        )

        print("Professional Multi-Code Scanner Initialized.")

    # --------------------------------------------------
    # DRAW DETECTION
    # --------------------------------------------------

    def draw_detection(self, frame, result):

        points = np.array(result["points"], dtype=np.int32)

        if points.size == 0:
            return

        is_qr = result["type"] == "QR Code"

        color = (
            (255, 140, 65)
            if is_qr
            else (80, 220, 120)
        )

        cv2.polylines(frame, [points], True, color, 3)

        x, y = points[0]

        cv2.putText(
            frame,
            result["type"],
            (int(x), max(int(y) - 12, 25)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            color,
            2
        )

    # --------------------------------------------------
    # CAMERA HEADER
    # --------------------------------------------------

    def draw_camera_header(self, frame, fps, qr_count, barcode_count):

        width = frame.shape[1]

        cv2.rectangle(
            frame,
            (0, 0),
            (width, 65),
            (25, 25, 25),
            -1
        )

        cv2.putText(
            frame,
            "LIVE MULTI-CODE SCANNER",
            (18, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.62,
            (255, 255, 255),
            2
        )

        sound_status = (
            "ON" if self.audio_alert.enabled else "OFF"
        )

        status = (
            f"FPS: {fps:.1f} | QR: {qr_count} | "
            f"BARCODES: {barcode_count} | SOUND: {sound_status}"
        )

        cv2.putText(
            frame,
            status,
            (18, 51),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.42,
            (0, 220, 255),
            1
        )

    # --------------------------------------------------
    # WRAPPED TEXT
    # --------------------------------------------------

    def draw_wrapped_text(self, panel, text, x, y, max_chars=36):

        text = str(text)

        if not text:
            text = "(Empty data)"

        for start in range(0, len(text), max_chars):

            if y > panel.shape[0] - 80:
                break

            line = text[start:start + max_chars]

            cv2.putText(
                panel,
                line,
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.40,
                (235, 235, 235),
                1
            )

            y += 18

        return y

    # --------------------------------------------------
    # INFORMATION PANEL
    # --------------------------------------------------

    def draw_information_panel(self, qr_count, barcode_count, fps):

        height = self.preview_height
        width = self.panel_width

        panel = np.zeros((height, width, 3), dtype=np.uint8)
        panel[:] = (28, 30, 36)

        cv2.rectangle(
            panel,
            (0, 0),
            (width, 75),
            (42, 45, 53),
            -1
        )

        cv2.putText(
            panel,
            "DETECTION DETAILS",
            (17, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.67,
            (255, 255, 255),
            2
        )

        cv2.putText(
            panel,
            "LIVE DECODED INFORMATION",
            (17, 55),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.40,
            (175, 185, 195),
            1
        )

        cv2.putText(
            panel,
            f"QR: {qr_count}",
            (17, 105),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 140, 65),
            2
        )

        cv2.putText(
            panel,
            f"BARCODES: {barcode_count}",
            (155, 105),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (80, 220, 120),
            2
        )

        cv2.putText(
            panel,
            f"UNIQUE RECORDS: {len(self.detection_history)}",
            (17, 132),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (230, 230, 230),
            1
        )

        cv2.putText(
            panel,
            f"FPS: {fps:.1f}",
            (270, 132),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.40,
            (0, 220, 255),
            1
        )

        cv2.line(
            panel,
            (15, 148),
            (width - 15, 148),
            (80, 85, 95),
            1
        )

        y = 177

        recent = sorted(
            self.recent_results.items(),
            key=lambda item: item[1]["last_seen"],
            reverse=True
        )

        recent = recent[:self.max_panel_records]

        if not recent:

            cv2.putText(
                panel,
                "Waiting for codes...",
                (17, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 220, 255),
                1
            )

        for index, (key, result) in enumerate(recent, start=1):

            if y > height - 90:
                break

            color = (
                (255, 140, 65)
                if result["type"] == "QR Code"
                else (80, 220, 120)
            )

            cv2.putText(
                panel,
                f"{index}. {result['type'][:25]}",
                (17, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.46,
                color,
                1
            )

            y += 21

            y = self.draw_wrapped_text(
                panel,
                result["data"],
                23,
                y
            )

            y += 9

        cv2.line(
            panel,
            (15, height - 65),
            (width - 15, height - 65),
            (80, 85, 95),
            1
        )

        cv2.putText(
            panel,
            "Q: EXIT C: CLEAR S: SAVE A: AUDIO",
            (17, height - 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.38,
            (220, 220, 220),
            1
        )

        cv2.putText(
            panel,
            "UNIFIED COMPUTER VISION SYSTEM",
            (17, height - 17),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.32,
            (145, 155, 165),
            1
        )

        return panel

    # --------------------------------------------------
    # COMBINE DETECTION ENGINES
    # --------------------------------------------------

    def detect_all_codes(self, frame):

        combined = {}

        zxing_results = self.barcode_detector.detect_results(
            frame,
            include_qr=True
        )

        for result in zxing_results:

            key = (result["type"], result["data"])
            combined[key] = result

        # OpenCV QR fallback
        _, qr_results = self.qr_detector.detect_and_decode(
            frame.copy()
        )

        for result in qr_results:

            data = result.get("data", "")

            if not data:
                continue

            key = ("QR Code", data)

            if key in combined:
                continue

            points = np.array(
                result["points"],
                dtype=np.int32
            )

            if points.size == 0:
                continue

            combined[key] = {
                "type": "QR Code",
                "data": data,
                "points": points.tolist(),
                "source": "OpenCV fallback"
            }

        return list(combined.values())

    # --------------------------------------------------
    # SAVE SCREENSHOT
    # --------------------------------------------------

    def save_screenshot(self, display):

        filename = (
            "scanner_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".jpg"
        )

        filepath = self.output_dir / filename

        if cv2.imwrite(str(filepath), display):
            print("\nScreenshot saved:", filepath)
        else:
            print("\nScreenshot could not be saved.")

    # --------------------------------------------------
    # CLEAR SESSION HISTORY
    # --------------------------------------------------

    def clear_history(self):

        self.detection_history.clear()
        self.recent_results.clear()
        self.active_codes.clear()

        print("\nSession detection history cleared.")
        print("Previously saved CSV records are preserved.")

    # --------------------------------------------------
    # MAIN SCANNER
    # --------------------------------------------------

    def scan(self):

        camera = cv2.VideoCapture(
            self.camera_index,
            cv2.CAP_DSHOW
        )

        if not camera.isOpened():
            camera = cv2.VideoCapture(self.camera_index)

        if not camera.isOpened():
            print("Error: Webcam could not be opened.")
            return

        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        cv2.resizeWindow(
            self.window_name,
            self.preview_width + self.panel_width,
            self.preview_height
        )

        print("\nPROFESSIONAL MULTI-CODE SCANNER STARTED")
        print("ZXing: QR + Barcode multi-format detection")
        print("OpenCV: QR fallback")
        print("CSV: Automatic detection event logging")
        print("Q = Exit | C = Clear | S = Screenshot | A = Audio ON/OFF")

        previous_time = time.perf_counter()
        fps = 0.0

        try:

            while True:

                success, frame = camera.read()

                if not success:
                    print("Error reading camera frame.")
                    break

                current_results = self.detect_all_codes(frame.copy())

                # Draw bounding boxes
                for result in current_results:
                    self.draw_detection(frame, result)

                now = time.monotonic()

                # Remove expired active codes
                self.active_codes = {
                    key: last_seen
                    for key, last_seen in self.active_codes.items()
                    if now - last_seen <= self.code_rearm_seconds
                }

                # Update history, audio and CSV
                for result in current_results:

                    key = (result["type"], result["data"])

                    self.recent_results[key] = {
                        "type": result["type"],
                        "data": result["data"],
                        "last_seen": now
                    }

                    # A new scan event occurs when code is not active
                    if key not in self.active_codes:

                        # Audio alert
                        self.audio_alert.play_scan_success(
                            result["type"]
                        )

                        # Green visual confirmation
                        self.last_scan_flash = now
                        self.last_scan_label = (
                            result["type"] + " SCANNED!"
                        )

                        # Save every new scan event to CSV
                        self.csv_logger.log_detection(
                            result["type"],
                            result["data"]
                        )

                        print("\nNEW DETECTION")
                        print("Type:", result["type"])
                        print("Data:", result["data"])

                    # Refresh active timestamp
                    self.active_codes[key] = now

                    # Keep unique session history
                    if key not in self.detection_history:

                        self.detection_history[key] = {
                            "type": result["type"],
                            "data": result["data"]
                        }

                # Remove old panel records
                self.recent_results = {
                    key: value
                    for key, value in self.recent_results.items()
                    if now - value["last_seen"]
                    <= self.recent_display_seconds
                }

                # Detection counts
                qr_count = sum(
                    1 for item in current_results
                    if item["type"] == "QR Code"
                )

                barcode_count = len(current_results) - qr_count

                # FPS calculation
                current_time = time.perf_counter()
                elapsed = current_time - previous_time

                if elapsed > 0:

                    instant_fps = 1.0 / elapsed

                    if fps == 0:
                        fps = instant_fps
                    else:
                        fps = (
                            0.85 * fps
                            + 0.15 * instant_fps
                        )

                previous_time = current_time

                # Visual confirmation flash
                if now - self.last_scan_flash < 0.8:

                    cv2.rectangle(
                        frame,
                        (0, 65),
                        (frame.shape[1], 105),
                        (30, 150, 60),
                        -1
                    )

                    cv2.putText(
                        frame,
                        self.last_scan_label,
                        (20, 94),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.75,
                        (255, 255, 255),
                        2
                    )

                # Header
                self.draw_camera_header(
                    frame,
                    fps,
                    qr_count,
                    barcode_count
                )

                # Resize preview
                preview = cv2.resize(
                    frame,
                    (self.preview_width, self.preview_height),
                    interpolation=cv2.INTER_AREA
                )

                # Information panel
                panel = self.draw_information_panel(
                    qr_count,
                    barcode_count,
                    fps
                )

                display = np.hstack((preview, panel))

                cv2.imshow(self.window_name, display)

                # Keyboard controls
                key = cv2.waitKey(1) & 0xFF

                if key == ord("q"):
                    break

                elif key == ord("c"):
                    self.clear_history()

                elif key == ord("s"):
                    self.save_screenshot(display)

                elif key == ord("a"):

                    if self.audio_alert.enabled:
                        self.audio_alert.disable()
                    else:
                        self.audio_alert.enable()

        finally:

            camera.release()
            cv2.destroyAllWindows()

        # Final session report
        print("\nSCANNING SESSION COMPLETED")

        print(
            "Total unique detections:",
            len(self.detection_history)
        )

        for index, result in enumerate(
            self.detection_history.values(),
            start=1
        ):

            print(f"\nRecord {index}")
            print("Type:", result["type"])
            print("Data:", result["data"])


if __name__ == "__main__":

    scanner = UnifiedWebcamScanner()
    scanner.scan()
