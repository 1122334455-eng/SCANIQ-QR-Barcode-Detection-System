
import os
import sys
import cv2

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "../..")
)

sys.path.insert(0, PROJECT_ROOT)

from src.utils.unified_detector import UnifiedDetector

IMAGE_PATH = os.path.join(
    PROJECT_ROOT,
    "dataset",
    "images",
    "multiple_qr_barcode_test.png"
)

OUTPUT_PATH = os.path.join(
    PROJECT_ROOT,
    "output",
    "images",
    "mixed_detection_result.png"
)

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

image = cv2.imread(IMAGE_PATH)

if image is None:
    print("ERROR: Test image not found!")
    raise SystemExit(1)

detector = UnifiedDetector()

# Correct method and return values
output_image, results = detector.detect_and_decode(
    image.copy()
)

print("\n" + "=" * 50)
print("MULTIPLE QR + BARCODE DETECTION TEST")
print("=" * 50)

qr_count = 0
barcode_count = 0

for index, result in enumerate(results, 1):

    code_type = result["type"]
    data = result["data"]

    print(f"\nDetection {index}")
    print("Type:", code_type)
    print("Data:", data)

    if code_type == "QR Code":
        qr_count += 1
    else:
        barcode_count += 1

total = len(results)

print("\n" + "=" * 50)
print("FINAL TEST RESULTS")
print("=" * 50)

print("QR Codes:", qr_count)
print("Barcodes:", barcode_count)
print("Total Detections:", total)
print("Expected Total: 6")

if total == 6 and qr_count == 3 and barcode_count == 3:
    print("\nTEST PASSED!")
else:
    print("\nTEST NEEDS REVIEW!")

cv2.imwrite(OUTPUT_PATH, output_image)

print("\nResult image saved:")
print(OUTPUT_PATH)
