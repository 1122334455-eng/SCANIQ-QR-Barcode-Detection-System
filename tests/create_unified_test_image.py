
import cv2
import numpy as np


qr = cv2.imread("dataset/images/multiple_qr_test.png")
barcode = cv2.imread("dataset/images/barcodes/code128.png")

if qr is None or barcode is None:
    raise FileNotFoundError("Test image not found.")

# Resize images
qr = cv2.resize(qr, (600, 600))
barcode = cv2.resize(barcode, (600, 250))

# White background
canvas = np.full((900, 650, 3), 255, dtype=np.uint8)

canvas[20:620, 25:625] = qr
canvas[630:880, 25:625] = barcode

cv2.imwrite(
    "dataset/images/unified_test.png",
    canvas
)

print("Unified test image created successfully!")
