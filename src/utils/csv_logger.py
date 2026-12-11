
import csv
import os
from datetime import datetime


class CSVLogger:

    def __init__(self, file_path="output/history/detection_history.csv"):

        self.file_path = file_path

        # Create folder automatically if it does not exist
        os.makedirs(
            os.path.dirname(self.file_path),
            exist_ok=True
        )

        # Create CSV file with headers if empty or new
        if (
            not os.path.exists(self.file_path)
            or os.path.getsize(self.file_path) == 0
        ):
            with open(
                self.file_path,
                mode="w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "Detection ID",
                    "Date",
                    "Time",
                    "Code Type",
                    "Decoded Data"
                ])

        print("CSV Detection History Initialized.")

    def log_detection(self, code_type, decoded_data):

        timestamp = datetime.now()

        detection_id = (
            timestamp.strftime("%Y%m%d%H%M%S%f")
        )

        date = timestamp.strftime("%Y-%m-%d")
        time = timestamp.strftime("%H:%M:%S")

        with open(
            self.file_path,
            mode="a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                detection_id,
                date,
                time,
                code_type,
                decoded_data
            ])

        print(
            f"CSV RECORD SAVED: {code_type} | {decoded_data}"
        )


if __name__ == "__main__":

    logger = CSVLogger()

    logger.log_detection(
        "QR Code",
        "https://www.google.com"
    )

    logger.log_detection(
        "EAN-13",
        "5901234123457"
    )

    print("\nCSV TEST COMPLETED!")
