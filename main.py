
import cv2

from src.utils.unified_detector import UnifiedDetector


def main():

    image_path = "dataset/images/unified_test.png"

    image = cv2.imread(image_path)

    if image is None:
        print("Test image not found!")
        return

    detector = UnifiedDetector()

    output_image, results = detector.detect_and_decode(image)

    print("\nUNIFIED QR + BARCODE REPORT")
    print("=" * 45)

    for index, result in enumerate(results, start=1):

        print(f"\nDetection ID: {index}")
        print("Type:", result["type"])
        print("Data:", result["data"])
        print("Decoded:", result["decoded"])

    print("\n" + "=" * 45)
    print("Total detections:", len(results))

    output_path = "output/images/unified_result.png"

    cv2.imwrite(output_path, output_image)

    print("Output saved:", output_path)


if __name__ == "__main__":
    main()
