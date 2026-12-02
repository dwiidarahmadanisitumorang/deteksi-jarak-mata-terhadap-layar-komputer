
import csv
import os
from datetime import datetime


class DetectionHistory:

    def __init__(self):
        self.folder = "data"
        self.file_path = os.path.join(
            self.folder,
            "riwayat_deteksi.csv"
        )

        os.makedirs(self.folder, exist_ok=True)

        if not os.path.exists(self.file_path):
            with open(
                self.file_path,
                mode="w",
                newline="",
                encoding="utf-8"
            ) as file:
                writer = csv.writer(file)
                writer.writerow([
                    "Tanggal",
                    "Waktu",
                    "Jarak (cm)",
                    "Status"
                ])

    def save(self, distance, status):

        waktu = datetime.now()

        with open(
            self.file_path,
            mode="a",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.writer(file)

            writer.writerow([
                waktu.strftime("%d-%m-%Y"),
                waktu.strftime("%H:%M:%S"),
                round(distance, 1),
                status
            ])
