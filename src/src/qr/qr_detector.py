
import cv2


class QRCodeDetector:

    def __init__(self):
        self.detector = cv2.QRCodeDetector()

    def detect_and_decode(self, image):

        if image is None:
            raise ValueError("Input image is empty.")

        success, decoded_info, points, _ = (
            self.detector.detectAndDecodeMulti(image)
        )

        results = []

        if success and points is not None:

            for index, (data, qr_points) in enumerate(
                zip(decoded_info, points), start=1
            ):

                qr_points = qr_points.astype(int)

                # Draw individual bounding box
                cv2.polylines(
                    image,
                    [qr_points],
                    isClosed=True,
                    color=(0, 255, 0),
                    thickness=3
                )

                # Label QR Code
                x, y = qr_points[0]

                label = f"QR {index}"

                if data:
                    label += f": {data[:25]}"

                cv2.putText(
                    image,
                    label,
                    (x, max(y - 10, 25)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

                results.append({
                    "id": index,
                    "type": "QR Code",
                    "data": data,
                    "decoded": bool(data),
                    "points": qr_points.tolist()
                })

        return image, results
