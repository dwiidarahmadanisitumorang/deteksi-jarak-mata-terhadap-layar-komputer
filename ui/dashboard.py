
import tkinter as tk
from tkinter import ttk, messagebox
import cv2
import time
import csv
import os

from PIL import Image, ImageTk

from core.camera import Camera
from core.eye_detection import EyeDetection
from core.distance import DistanceEstimator
from core.warning import DistanceWarning
from storage.history import DetectionHistory


class Dashboard:

    def __init__(self, root):
        self.root = root
        self.root.title("Deteksi Jarak Mata ke Layar Komputer")
        self.root.geometry("1000x680")
        self.root.minsize(900, 600)
        self.root.configure(bg="#F1F5F9")

        # Komponen deteksi
        self.camera = None
        self.detector = None
        self.estimator = None
        self.warning = None
        self.history = DetectionHistory()

        # Status program
        self.running = False
        self.calibrated = False
        self.calibrating = False
        self.calibration_samples = []
        self.calibration_start = None

        self.warning_count = 0
        self.previous_status = None
        self.photo = None

        self.build_ui()
        self.load_history()

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def build_ui(self):

        # BAGIAN JUDUL
        header = tk.Frame(
            self.root,
            bg="#1E293B",
            height=65
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="DETEKSI JARAK MATA KE LAYAR",
            font=("Arial", 17, "bold"),
            fg="white",
            bg="#1E293B"
        ).pack(anchor="w", padx=20, pady=(8, 0))

        tk.Label(
            header,
            text="Sistem Monitoring Jarak Mata secara Real-Time",
            font=("Arial", 9),
            fg="#CBD5E1",
            bg="#1E293B"
        ).pack(anchor="w", padx=20)

        # BAGIAN UTAMA
        main = tk.Frame(
            self.root,
            bg="#F1F5F9"
        )
        main.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        main.columnconfigure(0, weight=3)
        main.columnconfigure(1, weight=1)
        main.rowconfigure(0, weight=1)

        # PANEL KAMERA
        camera_panel = tk.Frame(
            main,
            bg="white",
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        camera_panel.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 10)
        )

        tk.Label(
            camera_panel,
            text="MONITOR KAMERA",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#1E293B"
        ).pack(anchor="w", padx=12, pady=8)

        self.camera_label = tk.Label(
            camera_panel,
            text="Kamera belum dimulai",
            font=("Arial", 13),
            bg="#0F172A",
            fg="white"
        )
        self.camera_label.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=5
        )

        # TOMBOL KONTROL
        controls = tk.Frame(
            camera_panel,
            bg="white"
        )
        controls.pack(pady=8)

        self.start_button = tk.Button(
            controls,
            text="MULAI DETEKSI",
            command=self.start_detection,
            bg="#16A34A",
            fg="white",
            activebackground="#15803D",
            activeforeground="white",
            disabledforeground="white",
            font=("Arial", 9, "bold"),
            width=15,
            relief="flat",
            cursor="hand2"
        )
        self.start_button.pack(side="left", padx=4)

        self.calibrate_button = tk.Button(
            controls,
            text="KALIBRASI",
            command=self.start_calibration,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            disabledforeground="white",
            font=("Arial", 9, "bold"),
            width=13,
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.calibrate_button.pack(side="left", padx=4)

        self.stop_button = tk.Button(
            controls,
            text="BERHENTI",
            command=self.stop_detection,
            bg="#DC2626",
            fg="white",
            activebackground="#B91C1C",
            activeforeground="white",
            disabledforeground="white",
            font=("Arial", 9, "bold"),
            width=13,
            relief="flat",
            cursor="hand2",
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=4)

        # PANEL INFORMASI
        info_panel = tk.Frame(
            main,
            bg="#F1F5F9",
            width=235
        )
        info_panel.grid(
            row=0,
            column=1,
            sticky="nsew"
        )
        info_panel.grid_propagate(False)

        tk.Label(
            info_panel,
            text="INFORMASI DETEKSI",
            font=("Arial", 11, "bold"),
            bg="#F1F5F9",
            fg="#1E293B"
        ).pack(anchor="w", pady=(0, 8))

        self.distance_value = self.create_info_card(
            info_panel,
            "JARAK SAAT INI",
            "-- cm"
        )

        self.status_value = self.create_info_card(
            info_panel,
            "STATUS JARAK",
            "MENUNGGU"
        )

        self.warning_value = self.create_info_card(
            info_panel,
            "TOTAL PERINGATAN",
            "0"
        )

        self.calibration_value = self.create_info_card(
            info_panel,
            "KALIBRASI",
            "BELUM"
        )

        # PANEL RIWAYAT
        history_panel = tk.Frame(
            self.root,
            bg="white",
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        history_panel.pack(
            fill="x",
            padx=15,
            pady=(0, 8)
        )

        tk.Label(
            history_panel,
            text="RIWAYAT DETEKSI",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#1E293B"
        ).pack(
            anchor="w",
            padx=12,
            pady=6
        )

        columns = (
            "tanggal",
            "waktu",
            "jarak",
            "status"
        )

        self.history_table = ttk.Treeview(
            history_panel,
            columns=columns,
            show="headings",
            height=3
        )

        self.history_table.heading(
            "tanggal",
            text="Tanggal"
        )
        self.history_table.heading(
            "waktu",
            text="Waktu"
        )
        self.history_table.heading(
            "jarak",
            text="Jarak (cm)"
        )
        self.history_table.heading(
            "status",
            text="Status"
        )

        self.history_table.column(
            "tanggal",
            width=150,
            anchor="center"
        )
        self.history_table.column(
            "waktu",
            width=130,
            anchor="center"
        )
        self.history_table.column(
            "jarak",
            width=130,
            anchor="center"
        )
        self.history_table.column(
            "status",
            width=250,
            anchor="center"
        )

        self.history_table.pack(
            fill="x",
            padx=12,
            pady=(0, 10)
        )

        # FOOTER
        tk.Label(
            self.root,
            text="Proyek Pengolahan Citra Digital | OpenCV dan MediaPipe",
            font=("Arial", 8),
            bg="#F1F5F9",
            fg="#64748B"
        ).pack(pady=(0, 5))

    def create_info_card(self, parent, title, value):

        card = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )
        card.pack(
            fill="x",
            pady=4
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 8, "bold"),
            bg="white",
            fg="#64748B"
        ).pack(
            anchor="w",
            padx=10,
            pady=(7, 2)
        )

        value_label = tk.Label(
            card,
            text=value,
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1E293B"
        )
        value_label.pack(
            anchor="w",
            padx=10,
            pady=(0, 7)
        )

        return value_label

    def start_detection(self):

        try:
            self.camera = Camera()
            self.detector = EyeDetection()

            self.estimator = DistanceEstimator(
                reference_distance=50.0
            )

            self.warning = DistanceWarning()

            self.running = True
            self.calibrated = False
            self.calibrating = False
            self.previous_status = None

            self.start_button.config(
                state="disabled"
            )
            self.calibrate_button.config(
                state="normal"
            )
            self.stop_button.config(
                state="normal"
            )

            self.status_value.config(
                text="MENUNGGU KALIBRASI",
                fg="#D97706"
            )

            self.root.after(
                10,
                self.update_frame
            )

        except Exception as error:

            self.stop_detection()

            messagebox.showerror(
                "Kesalahan",
                f"Kamera gagal dimulai:\n{error}"
            )

    def start_calibration(self):

        if not self.running:
            return

        self.calibrating = True
        self.calibrated = False
        self.calibration_samples = []
        self.calibration_start = time.time()

        self.previous_status = None

        self.calibration_value.config(
            text="PROSES...",
            fg="#D97706"
        )

        self.status_value.config(
            text="KALIBRASI",
            fg="#D97706"
        )

    def update_frame(self):

        if not self.running:
            return

        try:
            frame = self.camera.read()

            if frame is None:
                self.root.after(
                    10,
                    self.update_frame
                )
                return

            height, width, _ = frame.shape

            frame, results = self.detector.detect(
                frame
            )

            if results.multi_face_landmarks:

                landmarks = results.multi_face_landmarks[0]

                pixel_distance = self.estimator.get_eye_pixel_distance(
                    landmarks,
                    width,
                    height
                )

                # PROSES KALIBRASI
                if self.calibrating:

                    self.calibration_samples.append(
                        pixel_distance
                    )

                    elapsed = (
                        time.time() -
                        self.calibration_start
                    )

                    if elapsed >= 3:

                        if self.calibration_samples:

                            average_pixels = sum(
                                self.calibration_samples
                            ) / len(self.calibration_samples)

                            if self.estimator.calibrate(
                                average_pixels
                            ):
                                self.calibrated = True

                                self.calibration_value.config(
                                    text="BERHASIL",
                                    fg="#16A34A"
                                )

                        self.calibrating = False
                        self.calibration_samples = []

                # PROSES DETEKSI JARAK
                if self.calibrated:

                    distance = self.estimator.estimate(
                        pixel_distance
                    )

                    if distance is not None:

                        status, color = self.warning.check(
                            distance
                        )

                        # Menghitung peringatan
                        if status == "TERLALU DEKAT":

                            if self.previous_status != "TERLALU DEKAT":
                                self.warning_count += 1

                        # Menyimpan riwayat saat status berubah
                        if self.previous_status != status:

                            self.history.save(
                                distance,
                                status
                            )

                            self.add_history_row()

                        self.previous_status = status

                        # Alarm saat terlalu dekat
                        self.warning.speak_warning(
                            status
                        )

                        self.distance_value.config(
                            text=f"{distance:.1f} cm",
                            fg="#1E293B"
                        )

                        self.status_value.config(
                            text=status,
                            fg={
                                "TERLALU DEKAT": "#DC2626",
                                "JARAK NORMAL": "#16A34A",
                                "TERLALU JAUH": "#D97706"
                            }.get(status, "#1E293B")
                        )

                        self.warning_value.config(
                            text=str(self.warning_count),
                            fg="#DC2626"
                        )

                elif self.calibrating:

                    self.status_value.config(
                        text="KALIBRASI...",
                        fg="#D97706"
                    )

                else:

                    self.status_value.config(
                        text="BELUM DIKALIBRASI",
                        fg="#D97706"
                    )

            else:

                self.status_value.config(
                    text="WAJAH TIDAK TERDETEKSI",
                    fg="#DC2626"
                )

                self.previous_status = None

            # MENAMPILKAN KAMERA
            rgb_frame = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            image = Image.fromarray(
                rgb_frame
            )

            image = image.resize(
                (620, 349)
            )

            self.photo = ImageTk.PhotoImage(
                image=image
            )

            self.camera_label.config(
                image=self.photo,
                text=""
            )

            self.root.after(
                15,
                self.update_frame
            )

        except Exception as error:

            self.stop_detection()

            messagebox.showerror(
                "Kesalahan Deteksi",
                str(error)
            )

    def add_history_row(self):

        file_path = "data/riwayat_deteksi.csv"

        if not os.path.exists(file_path):
            return

        with open(
            file_path,
            mode="r",
            newline="",
            encoding="utf-8"
        ) as file:

            rows = list(
                csv.DictReader(file)
            )

        if rows:

            row = rows[-1]

            self.history_table.insert(
                "",
                "end",
                values=(
                    row["Tanggal"],
                    row["Waktu"],
                    row["Jarak (cm)"],
                    row["Status"]
                )
            )

            self.history_table.yview_moveto(1)

    def load_history(self):

        file_path = "data/riwayat_deteksi.csv"

        if not os.path.exists(file_path):
            return

        with open(
            file_path,
            mode="r",
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            for row in reader:

                if not all(
                    key in row
                    for key in [
                        "Tanggal",
                        "Waktu",
                        "Jarak (cm)",
                        "Status"
                    ]
                ):
                    continue

                self.history_table.insert(
                    "",
                    "end",
                    values=(
                        row["Tanggal"],
                        row["Waktu"],
                        row["Jarak (cm)"],
                        row["Status"]
                    )
                )

        self.history_table.yview_moveto(1)

    def stop_detection(self):

        self.running = False
        self.calibrating = False

        if self.detector is not None:
            self.detector.close()
            self.detector = None

        if self.warning is not None:
            self.warning.close()
            self.warning = None

        if self.camera is not None:
            self.camera.release()
            self.camera = None

        self.start_button.config(
            state="normal"
        )
        self.calibrate_button.config(
            state="disabled"
        )
        self.stop_button.config(
            state="disabled"
        )

        self.camera_label.config(
            image="",
            text="Kamera berhenti",
            fg="white",
            bg="#0F172A"
        )

        self.photo = None

        self.distance_value.config(
            text="-- cm"
        )

        self.status_value.config(
            text="BERHENTI",
            fg="#64748B"
        )

        self.calibration_value.config(
            text="BELUM",
            fg="#64748B"
        )

    def close(self):

        self.stop_detection()
        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()
    app = Dashboard(root)
    root.mainloop()
