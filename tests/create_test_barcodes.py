
import barcode
from barcode.writer import ImageWriter
from pathlib import Path

# Output directory
OUTPUT_DIR = Path("dataset/images/barcodes")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Test barcode formats and values
barcode_data = [
    ("ean13", "5901234123457"),
    ("ean8", "96385074"),
    ("upca", "01234567890"),
    ("code128", "SHARIF-CV-2026"),
    ("code39", "SHARIF123")
]

print("\nBARCODE DATASET GENERATION")
print("-" * 40)

for barcode_type, value in barcode_data:

    try:
        barcode_class = barcode.get_barcode_class(barcode_type)

        barcode_object = barcode_class(
            value,
            writer=ImageWriter()
        )

        filename = OUTPUT_DIR / barcode_type

        saved_path = barcode_object.save(
            str(filename),
            options={
                "module_width": 0.35,
                "module_height": 18,
                "quiet_zone": 6,
                "font_size": 12,
                "text_distance": 5
            }
        )

        print(f"{barcode_type.upper()}: Generated")
        print(f"File: {saved_path}")

    except Exception as error:
        print(f"{barcode_type.upper()}: Failed")
        print("Reason:", error)

print("\nDataset generation completed!")
print("Output directory:", OUTPUT_DIR)
