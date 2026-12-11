
import cv2
import numpy as np
import zxingcpp


class BarcodeDetector:

    def __init__(self):
        print("ZXing-C++ Multi-Format Detector Initialized.")

    # --------------------------------------------------
    # CREATE IMAGE VARIANTS
    # --------------------------------------------------

    def get_image_variants(self, image):

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        clahe = cv2.createCLAHE(
            clipLimit=2.0,
            tileGridSize=(8, 8)
        )

        enhanced = clahe.apply(gray)

        enlarged = cv2.resize(
            image,
            None,
            fx=2.0,
            fy=2.0,
            interpolation=cv2.INTER_CUBIC
        )

        enlarged_gray = cv2.resize(
            enhanced,
            None,
            fx=2.0,
            fy=2.0,
            interpolation=cv2.INTER_CUBIC
        )

        return [
            ("Original", image, 1.0),
            ("Enhanced", enhanced, 1.0),
            ("Upscaled", enlarged, 2.0),
            ("Upscaled Enhanced", enlarged_gray, 2.0)
        ]

    # --------------------------------------------------
    # MULTI-FORMAT DETECTION
    # --------------------------------------------------

    def detect_results(self, image, include_qr=True):

        if image is None:
            raise ValueError("Input image is empty.")

        detected = {}

        variants = self.get_image_variants(image)

        for variant_name, variant, scale in variants:

            try:

                results = zxingcpp.read_barcodes(
                    variant,
                    try_rotate=True,
                    try_downscale=True,
                    try_invert=True
                )

                for code in results:

                    if not code.text:
                        continue

                    code_format = str(code.format)

                    is_qr = (
                        "qr" in code_format.lower()
                    )

                    if is_qr and not include_qr:
                        continue

                    if is_qr:
                        display_format = "QR Code"
                    else:
                        display_format = code_format

                    key = (
                        display_format,
                        code.text
                    )

                    if key in detected:
                        continue

                    position = code.position

                    points = np.array([
                        [
                            position.top_left.x,
                            position.top_left.y
                        ],
                        [
                            position.top_right.x,
                            position.top_right.y
                        ],
                        [
                            position.bottom_right.x,
                            position.bottom_right.y
                        ],
                        [
                            position.bottom_left.x,
                            position.bottom_left.y
                        ]
                    ], dtype=np.float32)

                    # Convert enlarged coordinates
                    # back to original image dimensions
                    if scale != 1.0:
                        points = points / scale

                    points = points.astype(np.int32)

                    detected[key] = {
                        "id": len(detected) + 1,
                        "type": display_format,
                        "data": code.text,
                        "points": points.tolist(),
                        "source": variant_name
                    }

            except Exception as error:

                print(
                    f"Detection warning ({variant_name}):",
                    error
                )

        return list(detected.values())

    # --------------------------------------------------
    # DRAW RESULTS
    # --------------------------------------------------

    def detect_and_decode(self, image):

        if image is None:
            raise ValueError("Input image is empty.")

        results = self.detect_results(
            image,
            include_qr=True
        )

        for result in results:

            points = np.array(
                result["points"],
                dtype=np.int32
            )

            color = (
                (255, 140, 65)
                if result["type"] == "QR Code"
                else (80, 220, 120)
            )

            cv2.polylines(
                image,
                [points],
                True,
                color,
                3
            )

            x, y = points[0]

            cv2.putText(
                image,
                result["type"],
                (int(x), max(int(y) - 10, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2
            )

        return image, results
