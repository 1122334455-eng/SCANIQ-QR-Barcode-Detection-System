
import csv
import base64
import time
from pathlib import Path
from collections import Counter
from io import BytesIO, StringIO
from xml.sax.saxutils import escape

import cv2
import numpy as np

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer
)
from reportlab.lib.units import mm

from src.utils.unified_detector import UnifiedDetector
from src.utils.csv_logger import CSVLogger


# ==================================================
# APPLICATION CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = (
    BASE_DIR
    / "output"
    / "history"
    / "detection_history.csv"
)

EXPORT_COLUMNS = [
    "Detection ID",
    "Date",
    "Time",
    "Code Type",
    "Decoded Data"
]

app = Flask(__name__)

CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


# ==================================================
# INITIALIZE DETECTOR AND CSV LOGGER
# ==================================================

detector = UnifiedDetector()

logger = CSVLogger(
    file_path=str(CSV_PATH)
)


# ==================================================
# LIVE SCANNER CONFIGURATION
# ==================================================

recent_live_detections = {}

LIVE_REARM_SECONDS = 1.5

LIVE_EXPIRY_SECONDS = 5.0


# ==================================================
# HELPER: READ COMPLETE SCAN HISTORY
# ==================================================

def read_scan_records():

    if not CSV_PATH.exists():

        return []

    with open(
        CSV_PATH,
        mode="r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        reader = csv.DictReader(file)

        records = []

        for row in reader:

            records.append({

                column: row.get(column, "")

                for column in EXPORT_COLUMNS

            })

    return records


# ==================================================
# HEALTH CHECK API
# ==================================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({

        "status": "online",

        "application": "SCANIQ",

        "detector": "OpenCV + ZXing-C++",

        "features": [
            "Image Scanner",
            "Live QR Scanner",
            "Live Barcode Scanner",
            "CSV History",
            "Analytics",
            "CSV Export",
            "Excel Export",
            "PDF Export"
        ],

        "message": "Backend is running successfully."

    })


# ==================================================
# IMAGE SCANNER API
# ==================================================

@app.route("/api/scan/image", methods=["POST"])
def scan_image():

    try:

        if "image" not in request.files:

            return jsonify({
                "success": False,
                "message": "Please upload an image."
            }), 400

        file = request.files["image"]

        if not file.filename:

            return jsonify({
                "success": False,
                "message": "No image selected."
            }), 400

        image_bytes = file.read()

        if not image_bytes:

            return jsonify({
                "success": False,
                "message": "Uploaded image is empty."
            }), 400

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if image is None:

            return jsonify({
                "success": False,
                "message": "Invalid image file."
            }), 400

        output_image, results = detector.detect_and_decode(
            image
        )

        for result in results:

            if result.get("data"):

                logger.log_detection(
                    result["type"],
                    result["data"]
                )

        success, encoded_image = cv2.imencode(
            ".jpg",
            output_image
        )

        if not success:

            raise RuntimeError(
                "Could not encode processed image."
            )

        image_base64 = base64.b64encode(
            encoded_image.tobytes()
        ).decode("utf-8")

        return jsonify({

            "success": True,

            "message": "Image processed successfully.",

            "total_detections": len(results),

            "detections": results,

            "annotated_image": (
                "data:image/jpeg;base64,"
                + image_base64
            )

        })

    except Exception as error:

        app.logger.exception(
            "Image scanning failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# LIVE WEBCAM SCANNER API
# ==================================================

@app.route("/api/scan/live", methods=["POST"])
def scan_live():

    try:

        if "image" not in request.files:

            return jsonify({

                "success": False,

                "message": "No camera frame received."

            }), 400

        file = request.files["image"]

        image_bytes = file.read()

        if not image_bytes:

            return jsonify({

                "success": False,

                "message": "Camera frame is empty."

            }), 400

        image_array = np.frombuffer(
            image_bytes,
            dtype=np.uint8
        )

        image = cv2.imdecode(
            image_array,
            cv2.IMREAD_COLOR
        )

        if image is None:

            return jsonify({

                "success": False,

                "message": "Invalid camera frame."

            }), 400

        # QR + BARCODE DETECTION
        output_image, results = detector.detect_and_decode(
            image
        )

        # LIVE DETECTION DEBUGGING
        print("\n" + "=" * 55)

        print("SCANIQ LIVE DETECTION DEBUG")

        print("=" * 55)

        print(
            "LIVE FRAME SIZE:",
            image.shape
        )

        print(
            "TOTAL DETECTIONS:",
            len(results)
        )

        if results:

            for index, result in enumerate(
                results,
                start=1
            ):

                print(f"\nDETECTION #{index}")

                print(
                    "TYPE:",
                    result.get("type")
                )

                print(
                    "DATA:",
                    result.get("data")
                )

                print(
                    "POINTS:",
                    result.get("points")
                )

        else:

            print("NO QR CODE OR BARCODE DETECTED.")

        print("=" * 55 + "\n")

        # DUPLICATE DETECTION CONTROL
        current_time = time.monotonic()

        expired_keys = [

            key

            for key, last_seen
            in recent_live_detections.items()

            if current_time - last_seen > LIVE_EXPIRY_SECONDS

        ]

        for key in expired_keys:

            del recent_live_detections[key]

        # Log new and reappeared codes only
        for result in results:

            code_data = result.get("data", "")

            if not code_data:
                continue

            detection_key = (
                result["type"],
                code_data
            )

            last_seen = recent_live_detections.get(
                detection_key
            )

            if (

                last_seen is None

                or current_time - last_seen
                > LIVE_REARM_SECONDS

            ):

                logger.log_detection(
                    result["type"],
                    code_data
                )

            recent_live_detections[detection_key] = (
                current_time
            )

        return jsonify({

            "success": True,

            "message": "Live frame processed successfully.",

            "total_detections": len(results),

            "detections": results,

            "frame_width": int(image.shape[1]),

            "frame_height": int(image.shape[0])

        })

    except Exception as error:

        app.logger.exception(
            "Live scanning failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# SCAN HISTORY API
# ==================================================

@app.route("/api/history", methods=["GET"])
def scan_history():

    try:

        if not CSV_PATH.exists():

            return jsonify({

                "success": True,

                "total_records": 0,

                "history": []

            })

        with open(
            CSV_PATH,
            mode="r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            history = list(reader)

        history.reverse()

        return jsonify({

            "success": True,

            "total_records": len(history),

            "history": history[:100]

        })

    except Exception as error:

        app.logger.exception(
            "History retrieval failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# ANALYTICS API
# ==================================================

@app.route("/api/analytics", methods=["GET"])
def analytics():

    try:

        if not CSV_PATH.exists():

            return jsonify({

                "success": True,

                "total_scans": 0,

                "qr_scans": 0,

                "barcode_scans": 0,

                "unique_codes": 0,

                "code_types": {}

            })

        with open(
            CSV_PATH,
            mode="r",
            newline="",
            encoding="utf-8"
        ) as file:

            records = list(
                csv.DictReader(file)
            )

        types = Counter(

            record["Code Type"]

            for record in records

        )

        unique_codes = {

            (
                record["Code Type"],
                record["Decoded Data"]
            )

            for record in records

        }

        qr_scans = types.get(
            "QR Code",
            0
        )

        barcode_scans = (
            len(records) - qr_scans
        )

        return jsonify({

            "success": True,

            "total_scans": len(records),

            "qr_scans": qr_scans,

            "barcode_scans": barcode_scans,

            "unique_codes": len(unique_codes),

            "code_types": dict(types)

        })

    except Exception as error:

        app.logger.exception(
            "Analytics retrieval failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# EXPORT 1: CSV REPORT
# ==================================================

@app.route("/api/export/csv", methods=["GET"])
def export_csv():

    try:

        records = read_scan_records()

        # StringIO avoids the closed BytesIO issue
        text_output = StringIO(newline="")

        writer = csv.DictWriter(
            text_output,
            fieldnames=EXPORT_COLUMNS
        )

        writer.writeheader()

        writer.writerows(records)

        csv_bytes = text_output.getvalue().encode(
            "utf-8-sig"
        )

        output = BytesIO(csv_bytes)

        output.seek(0)

        return send_file(

            output,

            mimetype="text/csv",

            as_attachment=True,

            download_name="SCANIQ_Scan_History.csv"

        )

    except Exception as error:

        app.logger.exception(
            "CSV export failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# EXPORT 2: EXCEL REPORT
# ==================================================

@app.route("/api/export/excel", methods=["GET"])
def export_excel():

    try:

        records = read_scan_records()

        workbook = Workbook()

        worksheet = workbook.active

        worksheet.title = "SCANIQ Scan History"

        # Report title
        worksheet.merge_cells("A1:E1")

        title_cell = worksheet["A1"]

        title_cell.value = "SCANIQ SCAN HISTORY REPORT"

        title_cell.font = Font(
            name="Arial",
            size=16,
            bold=True,
            color="FFFFFF"
        )

        title_cell.fill = PatternFill(
            fill_type="solid",
            fgColor="172554"
        )

        title_cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        worksheet.row_dimensions[1].height = 32

        # Total records
        worksheet.merge_cells("A2:E2")

        worksheet["A2"] = (
            f"Total Scan Records: {len(records)}"
        )

        worksheet["A2"].font = Font(
            bold=True,
            color="334155"
        )

        # Table headers
        header_row = 4

        for column_index, column_name in enumerate(
            EXPORT_COLUMNS,
            start=1
        ):

            cell = worksheet.cell(
                row=header_row,
                column=column_index,
                value=column_name
            )

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="2563EB"
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        # Data rows
        for row_index, record in enumerate(
            records,
            start=header_row + 1
        ):

            for column_index, column_name in enumerate(
                EXPORT_COLUMNS,
                start=1
            ):

                cell = worksheet.cell(
                    row=row_index,
                    column=column_index,
                    value=record.get(column_name, "")
                )

                cell.alignment = Alignment(
                    vertical="center",
                    wrap_text=True
                )

                if row_index % 2 == 0:

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="EFF6FF"
                    )

        # Column widths
        column_widths = {
            "A": 24,
            "B": 15,
            "C": 15,
            "D": 20,
            "E": 55
        }

        for column, width in column_widths.items():

            worksheet.column_dimensions[column].width = width

        worksheet.freeze_panes = "A5"

        worksheet.auto_filter.ref = (
            f"A4:E{max(4, header_row + len(records))}"
        )

        output = BytesIO()

        workbook.save(output)

        output.seek(0)

        return send_file(

            output,

            mimetype=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            as_attachment=True,

            download_name="SCANIQ_Scan_History.xlsx"

        )

    except Exception as error:

        app.logger.exception(
            "Excel export failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# EXPORT 3: PDF REPORT
# ==================================================

@app.route("/api/export/pdf", methods=["GET"])
def export_pdf():

    try:

        records = read_scan_records()

        output = BytesIO()

        document = SimpleDocTemplate(

            output,

            pagesize=landscape(A4),

            rightMargin=12 * mm,

            leftMargin=12 * mm,

            topMargin=12 * mm,

            bottomMargin=12 * mm

        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(

            "SCANIQTitle",

            parent=styles["Title"],

            fontSize=19,

            leading=23,

            textColor=colors.HexColor("#172554"),

            alignment=TA_CENTER,

            spaceAfter=8

        )

        subtitle_style = ParagraphStyle(

            "SCANIQSubtitle",

            parent=styles["Normal"],

            fontSize=9,

            leading=12,

            textColor=colors.HexColor("#475569"),

            alignment=TA_CENTER,

            spaceAfter=15

        )

        cell_style = ParagraphStyle(

            "TableCell",

            parent=styles["Normal"],

            fontSize=7,

            leading=9,

            wordWrap="CJK"

        )

        header_style = ParagraphStyle(

            "TableHeader",

            parent=cell_style,

            textColor=colors.white,

            fontName="Helvetica-Bold"

        )

        story = []

        story.append(
            Paragraph(
                "SCANIQ SCAN HISTORY REPORT",
                title_style
            )
        )

        story.append(
            Paragraph(
                f"Total Scan Records: {len(records)}",
                subtitle_style
            )
        )

        table_data = [[

            Paragraph(
                escape(column),
                header_style
            )

            for column in EXPORT_COLUMNS

        ]]

        for record in records:

            row = []

            for column in EXPORT_COLUMNS:

                value = str(
                    record.get(column, "")
                )

                row.append(
                    Paragraph(
                        escape(value),
                        cell_style
                    )
                )

            table_data.append(row)

        if not records:

            table_data.append([

                Paragraph(
                    "No scan records available.",
                    cell_style
                ),

                "",
                "",
                "",
                ""

            ])

        report_table = Table(

            table_data,

            colWidths=[
                42 * mm,
                25 * mm,
                25 * mm,
                32 * mm,
                130 * mm
            ],

            repeatRows=1,

            hAlign="LEFT"

        )

        report_table.setStyle(

            TableStyle([

                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    colors.HexColor("#172554")
                ),

                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white
                ),

                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    colors.HexColor("#CBD5E1")
                ),

                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP"
                ),

                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),

                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6
                ),

                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),

                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    7
                ),

                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#EFF6FF")
                    ]
                )

            ])

        )

        story.append(report_table)

        story.append(
            Spacer(1, 10)
        )

        document.build(story)

        output.seek(0)

        return send_file(

            output,

            mimetype="application/pdf",

            as_attachment=True,

            download_name="SCANIQ_Scan_History.pdf"

        )

    except Exception as error:

        app.logger.exception(
            "PDF export failed"
        )

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


# ==================================================
# RUN FLASK SERVER
# ==================================================

if __name__ == "__main__":

    print("\n" + "=" * 55)

    print("SCANIQ PYTHON BACKEND")

    print("=" * 55)

    print("API Server:   http://127.0.0.1:5000")

    print("Health:       /api/health")

    print("Image:        /api/scan/image")

    print("Live Scan:    /api/scan/live")

    print("History:      /api/history")

    print("Analytics:    /api/analytics")

    print("CSV Export:   /api/export/csv")

    print("Excel Export: /api/export/excel")

    print("PDF Export:   /api/export/pdf")

    print("=" * 55 + "\n")

    app.run(

        host="127.0.0.1",

        port=5000,

        debug=False,

        threaded=True

    )
