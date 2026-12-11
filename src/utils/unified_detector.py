
import cv2
import numpy as np

from src.qr.qr_detector import QRCodeDetector
from src.barcode.barcode_detector import BarcodeDetector


class UnifiedDetector:

    def __init__(self):
        self.qr_detector = QRCodeDetector()
        self.barcode_detector = BarcodeDetector()

        print("Unified QR + Barcode Detector Initialized.")

    def detect_and_decode(self, image):

        if image is None:
            raise ValueError("Input image is empty.")

        output_image = image.copy()
        combined_results = []

        # QR detection
        _, qr_results = self.qr_detector.detect_and_decode(
            output_image.copy()
        )

        # Barcode detection
        barcode_results = self.barcode_detector.detect_results(
            output_image.copy(),
            include_qr=False
        )

        # Process QR results
        for result in qr_results:

            points = np.array(
                result["points"],
                dtype=np.int32
            )

            color = (255, 140, 65)

            cv2.polylines(
                output_image,
                [points],
                True,
                color,
                3
            )

            x, y = points[0]

            cv2.putText(
                output_image,
                "QR CODE",
                (int(x), max(int(y) - 10, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

            combined_results.append({
                "type": "QR Code",
                "data": result["data"],
                "decoded": bool(result["data"]),
                "points": points.tolist()
            })

        # Process barcode results
        for result in barcode_results:

            points = np.array(
                result["points"],
                dtype=np.int32
            )

            color = (80, 220, 120)

            cv2.polylines(
                output_image,
                [points],
                True,
                color,
                3
            )

            x, y = points[0]

            cv2.putText(
                output_image,
                result["type"],
                (int(x), max(int(y) - 10, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

            combined_results.append({
                "type": result["type"],
                "data": result["data"],
                "decoded": True,
                "points": points.tolist()
            })

        return output_image, combined_results
