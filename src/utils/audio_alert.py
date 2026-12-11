
import winsound
import threading


class AudioAlert:

    def __init__(self, enabled=True):

        self.enabled = enabled

        # Different tones for different code types
        self.tones = {
            "QR Code": [
                (1200, 100),
                (1600, 100)
            ],

            "Barcode": [
                (1800, 120)
            ]
        }

        print("Audio Alert System Initialized.")

    def play_scan_success(self, code_type):

        if not self.enabled:
            return

        if code_type == "QR Code":
            tone_sequence = self.tones["QR Code"]
        else:
            tone_sequence = self.tones["Barcode"]

        # Play sound without blocking webcam scanning
        thread = threading.Thread(
            target=self._play_sequence,
            args=(tone_sequence,),
            daemon=True
        )

        thread.start()

    def _play_sequence(self, sequence):

        try:

            for frequency, duration in sequence:

                winsound.Beep(
                    frequency,
                    duration
                )

        except RuntimeError as error:

            print("Audio warning:", error)

    def enable(self):
        self.enabled = True
        print("Audio alerts enabled.")

    def disable(self):
        self.enabled = False
        print("Audio alerts disabled.")


if __name__ == "__main__":

    alert = AudioAlert()

    print("\nTesting QR Code sound...")
    alert.play_scan_success("QR Code")

    input("Press Enter to test Barcode sound...")

    alert.play_scan_success("Barcode")

    input("Press Enter to exit...")
