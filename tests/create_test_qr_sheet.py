
import qrcode
from PIL import Image

# Different QR Code data
qr_data = [
    "https://www.google.com",
    "https://www.github.com",
    "https://www.python.org",
    "Sharif Ullah - Computer Vision Project"
]

# Create QR images
qr_images = []

for data in qr_data:

    qr = qrcode.QRCode(
        version=2,
        box_size=8,
        border=4
    )

    qr.add_data(data)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    qr_images.append(qr_image)

# Create white background
sheet = Image.new("RGB", (850, 850), "white")

# Arrange QR Codes in 2x2 grid
positions = [
    (50, 50),
    (450, 50),
    (50, 450),
    (450, 450)
]

for qr_image, position in zip(qr_images, positions):
    sheet.paste(qr_image, position)

# Save test image
sheet.save("dataset/images/multiple_qr_test.png")

print("Multiple QR Code test image created!")
print("Total QR Codes:", len(qr_images))
print("Saved: dataset/images/multiple_qr_test.png")
