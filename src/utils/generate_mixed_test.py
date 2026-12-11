
import os
import qrcode
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw

# Output directory
OUTPUT_DIR = "dataset/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Canvas
canvas = Image.new("RGB", (1600, 1100), "white")
draw = ImageDraw.Draw(canvas)

# Title
draw.text((450, 20), "MULTIPLE QR + BARCODE TEST", fill="black")

# Generate QR codes
qr_data = [
    "https://www.google.com",
    "https://www.github.com",
    "Sharif Ullah - AI Engineer"
]

qr_positions = [
    (100, 100),
    (600, 100),
    (1100, 100)
]

for index, (data, position) in enumerate(zip(qr_data, qr_positions), 1):
    qr = qrcode.QRCode(
        version=None,
        box_size=8,
        border=4
    )
    qr.add_data(data)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert("RGB")

    qr_image = qr_image.resize((250, 250))
    canvas.paste(qr_image, position)

    draw.text(
        (position[0], position[1] + 260),
        f"QR CODE {index}",
        fill="black"
    )

# Generate barcode images
barcode_data = [
    ("ean13", "5901234123457"),
    ("ean13", "4006381333931"),
    ("code128", "SHARIF12345")
]

barcode_positions = [
    (100, 550),
    (600, 550),
    (1100, 550)
]

for index, ((barcode_type, data), position) in enumerate(
    zip(barcode_data, barcode_positions), 1
):
    barcode_class = barcode.get_barcode_class(barcode_type)

    barcode_image = barcode_class(
        data,
        writer=ImageWriter()
    ).render(
        writer_options={
            "module_width": 0.35,
            "module_height": 18,
            "quiet_zone": 8,
            "font_size": 12,
            "text_distance": 5
        }
    ).convert("RGB")

    barcode_image.thumbnail((420, 250))
    canvas.paste(barcode_image, position)

    draw.text(
        (position[0], position[1] + 260),
        f"{barcode_type.upper()} BARCODE {index}",
        fill="black"
    )

# Save image
output_path = os.path.join(
    OUTPUT_DIR,
    "multiple_qr_barcode_test.png"
)

canvas.save(output_path)

print("\nMIXED TEST IMAGE GENERATED SUCCESSFULLY!")
print("QR Codes: 3")
print("EAN-13 Barcodes: 2")
print("Code 128 Barcodes: 1")
print("Total Codes: 6")
print("Output:", output_path)
