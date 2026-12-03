
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from crypto_engine import CryptoEngine, MAX_FILE_SIZE


class PerformanceTesting(tk.Frame):

    BG = "#0F172A"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    SUCCESS = "#4ADE80"

    def __init__(self, parent, navigate):
        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
        self.engine = CryptoEngine()
        self.selected_file = None
        self.last_result = None
        self.chart_canvas = None

        self.create_ui()

    def create_ui(self):

        header = tk.Frame(self, bg=self.BG)
        header.pack(fill="x", padx=30, pady=20)

        tk.Button(
            header,
            text="Back to Dashboard",
            bg="#334155",
            fg="white",
            relief="flat",
            padx=15,
            pady=8,
            command=lambda: self.navigate("dashboard")
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Performance Testing",
            font=("Arial", 26, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w", pady=(20, 5))

        tk.Label(
            header,
            text="Measure encryption and decryption performance",
            font=("Arial", 12),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w")

        control = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=20
        )

        control.pack(fill="x", padx=30, pady=10)

        self.file_label = tk.Label(
            control,
            text="No file selected",
            bg=self.CARD,
            fg=self.MUTED,
            font=("Arial", 12),
            wraplength=800
        )

        self.file_label.pack(anchor="w", pady=5)

        buttons = tk.Frame(control, bg=self.CARD)
        buttons.pack(fill="x", pady=10)

        self.create_button(
            buttons,
            "Browse File",
            self.select_file
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Run Performance Test",
            self.run_test,
            self.SUCCESS
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Reset",
            self.reset,
            "#94A3B8"
        ).pack(side="left", padx=5)

        content = tk.Frame(self, bg=self.BG)

        content.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        result_frame = tk.Frame(
            content,
            bg=self.CARD,
            padx=15,
            pady=15
        )

        result_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 5)
        )

        tk.Label(
            result_frame,
            text="Performance Result",
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        self.result = ScrolledText(
            result_frame,
            bg=self.BG,
            fg=self.SUCCESS,
            font=("Courier", 11),
            wrap="word",
            width=40,
            height=20,
            state="disabled"
        )

        self.result.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.chart_frame = tk.Frame(
            content,
            bg=self.CARD,
            padx=15,
            pady=15
        )

        self.chart_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(5, 0)
        )

        tk.Label(
            self.chart_frame,
            text="Performance Chart",
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        self.chart_area = tk.Frame(
            self.chart_frame,
            bg=self.CARD
        )

        self.chart_area.pack(
            fill="both",
            expand=True
        )

        self.draw_chart(0, 0)

    def create_button(
        self, parent, text, command, color=None
    ):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.PRIMARY,
            fg=self.BG,
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=15,
            pady=10,
            cursor="hand2"
        )

    def select_file(self):

        path = filedialog.askopenfilename(
            title="Select File for Performance Testing",
            filetypes=[
                ("All Files", "*"),
                ("PDF Documents", "*.pdf"),
                ("Images", "*.jpg *.jpeg *.png"),
                ("Audio", "*.mp3 *.wav"),
                ("Video", "*.mp4 *.avi"),
                ("Text", "*.txt")
            ]
        )

        if not path:
            return

        file = Path(path)

        if file.stat().st_size > MAX_FILE_SIZE:

            messagebox.showerror(
                "File Too Large",
                "Maximum file size is 10 MiB."
            )

            return

        if file.stat().st_size == 0:

            messagebox.showerror(
                "Empty File",
                "Please select a non-empty file."
            )

            return

        self.selected_file = file

        self.file_label.config(
            text=(
                f"Selected: {file.name}\n"
                f"Size: {file.stat().st_size / 1024:.2f} KiB"
            ),
            fg=self.PRIMARY
        )

    @staticmethod
    def calculate_hash(path):

        sha256 = hashlib.sha256()

        with open(path, "rb") as file:

            for chunk in iter(
                lambda: file.read(65536), b""
            ):
                sha256.update(chunk)

        return sha256.hexdigest()

    def run_test(self):

        if self.selected_file is None:

            messagebox.showwarning(
                "Warning",
                "Select a file first."
            )

            return

        if not (
            self.engine.public_key_path.exists()
            and self.engine.private_key_path.exists()
        ):

            messagebox.showwarning(
                "RSA Keys",
                "Generate RSA keys from the dashboard first."
            )

            return

        password = simpledialog.askstring(
            "Private Key Password",
            "Enter your private key password:",
            show="*",
            parent=self
        )

        if password is None:
            return

        try:

            original = self.selected_file
            original_size = original.stat().st_size

            if not 0 < original_size <= MAX_FILE_SIZE:
                raise ValueError("Invalid file size.")

            original_hash = self.calculate_hash(original)

            with TemporaryDirectory(
                prefix="rsa_performance_"
            ) as temp_dir:

                temp_dir = Path(temp_dir)

                encrypted = temp_dir / (
                    original.name + ".rsa"
                )

                decrypted = temp_dir / (
                    "decrypted_" + original.name
                )

                enc_result = self.engine.encrypt_file(
                    original,
                    encrypted
                )

                dec_result = self.engine.decrypt_file(
                    encrypted,
                    decrypted,
                    password
                )

                encryption_time = enc_result["time"]
                decryption_time = dec_result["time"]

                encrypted_size = encrypted.stat().st_size
                decrypted_size = decrypted.stat().st_size

                decrypted_hash = self.calculate_hash(
                    decrypted
                )

                integrity = (
                    original_hash == decrypted_hash
                )

                size_mib = original_size / (1024 * 1024)

                encryption_speed = (
                    size_mib / encryption_time
                    if encryption_time > 0 else 0
                )

                decryption_speed = (
                    size_mib / decryption_time
                    if decryption_time > 0 else 0
                )

                overhead = (
                    (encrypted_size - original_size)
                    / original_size
                ) * 100

                self.last_result = {
                    "filename": original.name,
                    "original_size": original_size,
                    "encrypted_size": encrypted_size,
                    "decrypted_size": decrypted_size,
                    "encryption_time": encryption_time,
                    "decryption_time": decryption_time,
                    "encryption_speed": encryption_speed,
                    "decryption_speed": decryption_speed,
                    "original_hash": original_hash,
                    "decrypted_hash": decrypted_hash,
                    "integrity": integrity
                }

                lines = [
                    "=" * 40,
                    "PERFORMANCE TEST RESULT",
                    "=" * 40,
                    "",
                    f"File: {original.name}",
                    f"Original Size: {original_size:,} bytes",
                    f"Encrypted Size: {encrypted_size:,} bytes",
                    f"Decrypted Size: {decrypted_size:,} bytes",
                    "",
                    "ENCRYPTION PERFORMANCE",
                    f"Time: {encryption_time:.6f} seconds",
                    f"Speed: {encryption_speed:.4f} MiB/s",
                    "",
                    "DECRYPTION PERFORMANCE",
                    f"Time: {decryption_time:.6f} seconds",
                    f"Speed: {decryption_speed:.4f} MiB/s",
                    "",
                    f"Total Time: "
                    f"{encryption_time + decryption_time:.6f} s",
                    f"File Overhead: {overhead:.2f}%",
                    "",
                    "SHA-256 VERIFICATION",
                    "",
                    "Original Hash:",
                    original_hash,
                    "",
                    "Decrypted Hash:",
                    decrypted_hash,
                    "",
                    f"Integrity: "
                    f"{'VALID' if integrity else 'INVALID'}",
                    "",
                    "=" * 40,
                    "STATUS: SUCCESS"
                    if integrity else "STATUS: FAILED",
                    "=" * 40
                ]

                self.show_result("\n".join(lines))

                self.draw_chart(
                    encryption_time,
                    decryption_time
                )

            if integrity:

                messagebox.showinfo(
                    "Performance Testing",
                    "Performance test completed successfully."
                )

            else:

                messagebox.showerror(
                    "Integrity Error",
                    "Original and decrypted hashes differ."
                )

        except Exception as error:

            self.last_result = None

            self.show_result(
                f"STATUS: FAILED\n\n{error}"
            )

            self.draw_chart(0, 0)

            messagebox.showerror(
                "Performance Test Failed",
                str(error)
            )

    def draw_chart(
        self, encryption_time, decryption_time
    ):

        if self.chart_canvas is not None:

            self.chart_canvas.get_tk_widget().destroy()

        figure = Figure(
            figsize=(5, 4),
            dpi=100,
            facecolor=self.CARD
        )

        ax = figure.add_subplot(111)
        ax.set_facecolor(self.BG)

        labels = ["Encryption", "Decryption"]

        values = [
            encryption_time * 1000,
            decryption_time * 1000
        ]

        bars = ax.bar(
            labels,
            values,
            color=[self.PRIMARY, self.SUCCESS],
            width=0.5
        )

        ax.set_title(
            "Processing Time",
            color="white",
            fontsize=13
        )

        ax.set_ylabel(
            "Time (milliseconds)",
            color="white"
        )

        ax.tick_params(colors="white")

        ax.grid(
            axis="y",
            alpha=0.2,
            linestyle="--"
        )

        ax.set_ylim(
            0,
            max(max(values) * 1.25, 0.001)
        )

        for spine in ax.spines.values():
            spine.set_color("#64748B")

        for bar, value in zip(bars, values):

            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value,
                f"{value:.3f} ms",
                ha="center",
                va="bottom",
                color="white",
                fontsize=10
            )

        figure.tight_layout()

        self.chart_canvas = FigureCanvasTkAgg(
            figure,
            master=self.chart_area
        )

        self.chart_canvas.draw()

        self.chart_canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

    def show_result(self, text):

        self.result.config(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", text)
        self.result.config(state="disabled")

    def reset(self):

        self.selected_file = None
        self.last_result = None

        self.file_label.config(
            text="No file selected",
            fg=self.MUTED
        )

        self.show_result("")
        self.draw_chart(0, 0)


# PERFORMANCE TESTING PREVIEW

if __name__ == "__main__":

    root = tk.Tk()

    root.title("Performance Testing")
    root.geometry("1100x850")
    root.configure(bg="#0F172A")

    performance = PerformanceTesting(
        root,
        lambda page: root.destroy()
    )

    performance.pack(
        fill="both",
        expand=True
    )

    root.mainloop()
