
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import cv2

from src.barcode.barcode_detector import BarcodeDetector


def main():

    print("\nMULTI QR + BARCODE IMAGE TEST")
    print("=" * 50)

    image_path = input(
        "Enter image path: "
    ).strip().strip('"')

    if not image_path:
        print("No image path provided.")
        return

    image = cv2.imread(image_path)

    if image is None:
        print("Error: Image could not be loaded.")
        return

    print("\nImage dimensions:", image.shape[1], "x", image.shape[0])

    detector = BarcodeDetector()

    results = detector.detect_results(
        image,
        include_qr=True
    )

    print("\nDETECTION REPORT")
    print("=" * 50)

    qr_count = 0
    barcode_count = 0

    for index, result in enumerate(results, start=1):

        print(f"\nDetection {index}")
        print("Type:", result["type"])
        print("Data:", result["data"])
        print("Source:", result["source"])

        if result["type"] == "QR Code":
            qr_count += 1
            color = (255, 140, 65)
        else:
            barcode_count += 1
            color = (80, 220, 120)

        points = cv2.convexHull(
            cv2.UMat(
                __import__("numpy").array(
                    result["points"],
                    dtype="int32"
                )
            ).get()
        )

        cv2.polylines(
            image,
            [points],
            True,
            color,
            3
        )

    print("\n" + "=" * 50)
    print("QR CODES:", qr_count)
    print("BARCODES:", barcode_count)
    print("TOTAL:", len(results))

    output_dir = PROJECT_ROOT / "output" / "images"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "mixed_codes_test_result.png"

    cv2.imwrite(str(output_path), image)

    print("\nAnnotated image saved:", output_path)

    cv2.imshow(
        "Mixed QR + Barcode Test",
        cv2.resize(image, (800, 500))
    )

    print("\nPress any key to close the image.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
