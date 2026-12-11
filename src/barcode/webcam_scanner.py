
import cv2
import zxingcpp
import numpy as np


def main():

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Webcam could not be opened.")
        return

    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    print("Professional Barcode Scanner Started!")
    print("Press Q to exit.")

    last_results = []

    while True:

        success, frame = camera.read()

        if not success:
            print("Error reading webcam.")
            break

        barcodes = zxingcpp.read_barcodes(frame)

        current_results = []

        for barcode in barcodes:

            data = barcode.text
            barcode_format = str(barcode.format)

            position = barcode.position

            points = np.array([
                [position.top_left.x, position.top_left.y],
                [position.top_right.x, position.top_right.y],
                [position.bottom_right.x, position.bottom_right.y],
                [position.bottom_left.x, position.bottom_left.y]
            ], dtype=np.int32)

            cv2.polylines(
                frame,
                [points],
                True,
                (0, 255, 0),
                3
            )

            x = int(position.top_left.x)
            y = int(position.top_left.y)

            current_results.append({
                "format": barcode_format,
                "data": data
            })

            cv2.putText(
                frame,
                barcode_format,
                (x, max(y - 12, 25)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        if current_results:
            last_results = current_results

        # Professional information panel
        panel_height = 160

        overlay = frame.copy()

        cv2.rectangle(
            overlay,
            (10, 10),
            (600, panel_height),
            (25, 25, 25),
            -1
        )

        cv2.addWeighted(
            overlay,
            0.75,
            frame,
            0.25,
            0,
            frame
        )

        cv2.putText(
            frame,
            "PROFESSIONAL BARCODE SCANNER",
            (25, 42),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        if current_results:

            result = current_results[0]

            cv2.putText(
                frame,
                "STATUS: BARCODE DETECTED",
                (25, 78),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                "FORMAT: " + result["format"],
                (25, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "DATA: " + result["data"][:45],
                (25, 142),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )

        else:

            cv2.putText(
                frame,
                "STATUS: SCANNING...",
                (25, 85),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "Show a barcode to the camera",
                (25, 125),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                1
            )

        cv2.imshow("Professional Barcode Scanner", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    print("Professional Barcode Scanner stopped.")


if __name__ == "__main__":
    main()
