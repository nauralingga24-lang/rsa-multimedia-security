
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from crypto_engine import BASE_DIR


class ReportGenerator(tk.Frame):

    BG = "#0F172A"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    SUCCESS = "#4ADE80"

    def __init__(
        self,
        parent,
        navigate,
        performance_data=None,
        security_data=None
    ):

        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
        self.performance_data = performance_data
        self.security_data = security_data

        self.create_ui()
        self.refresh_preview()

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
            text="Report Generator",
            font=("Arial", 26, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w", pady=(20, 5))

        tk.Label(
            header,
            text="Generate RSA security and performance reports",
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

        tk.Label(
            control,
            text="PDF Report Information",
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        tk.Label(
            control,
            text="Report Title",
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w", pady=(15, 5))

        self.title_entry = tk.Entry(
            control,
            font=("Arial", 12),
            bg=self.BG,
            fg="white",
            insertbackground="white"
        )

        self.title_entry.pack(fill="x", ipady=8)

        self.title_entry.insert(
            0,
            "RSA Multimedia Security Report"
        )

        tk.Label(
            control,
            text="Author Name",
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w", pady=(15, 5))

        self.author_entry = tk.Entry(
            control,
            font=("Arial", 12),
            bg=self.BG,
            fg="white",
            insertbackground="white"
        )

        self.author_entry.pack(fill="x", ipady=8)

        buttons = tk.Frame(control, bg=self.CARD)
        buttons.pack(fill="x", pady=15)

        self.create_button(
            buttons,
            "Refresh Preview",
            self.refresh_preview
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Generate PDF",
            self.generate_pdf,
            self.SUCCESS
        ).pack(side="left", padx=5)

        preview_frame = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=15
        )

        preview_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(10, 20)
        )

        tk.Label(
            preview_frame,
            text="Report Preview",
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        self.preview = ScrolledText(
            preview_frame,
            bg=self.BG,
            fg=self.SUCCESS,
            font=("Courier", 11),
            wrap="word",
            state="disabled"
        )

        self.preview.pack(
            fill="both",
            expand=True,
            pady=10
        )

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

    def refresh_preview(self):

        lines = [
            "=" * 50,
            self.title_entry.get(),
            "=" * 50,
            "",
            f"Author: {self.author_entry.get()}",
            f"Date: {datetime.now():%d-%m-%Y %H:%M:%S}",
            "",
            "SYSTEM INFORMATION",
            "RSA Key Size: 3072 bits",
            "Symmetric Algorithm: AES-256-GCM",
            "Hash Algorithm: SHA-256",
            "Maximum File Size: 10 MiB",
            "",
            "SUPPORTED MEDIA",
            "- Text",
            "- Image",
            "- Audio",
            "- Document",
            "- Video",
            "",
            "PERFORMANCE TEST RESULT"
        ]

        if self.performance_data:

            data = self.performance_data

            lines.extend([
                f"File: {data['filename']}",
                f"Original Size: {data['original_size']} bytes",
                f"Encryption Time: {data['encryption_time']:.6f} s",
                f"Decryption Time: {data['decryption_time']:.6f} s",
                f"Integrity: {'VALID' if data['integrity'] else 'INVALID'}"
            ])

        else:

            lines.append(
                "No performance test data available."
            )

        lines.extend([
            "",
            "SECURITY TEST RESULT"
        ])

        if self.security_data:

            for name, passed in self.security_data["tests"].items():

                lines.append(
                    f"{name}: {'PASS' if passed else 'FAIL'}"
                )

            lines.append(
                f"Total Passed: "
                f"{self.security_data['passed']}/"
                f"{self.security_data['total']}"
            )

        else:

            lines.append(
                "No security test data available."
            )

        lines.extend([
            "",
            "=" * 50,
            "END OF REPORT",
            "=" * 50
        ])

        self.preview.config(state="normal")
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", "\n".join(lines))
        self.preview.config(state="disabled")

    def create_table(self, rows):

        table = Table(
            rows,
            colWidths=[220, 250],
            repeatRows=1
        )

        table.setStyle(TableStyle([

            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#1E293B")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),

            ("FONTNAME", (0, 1), (-1, -1),
             "Helvetica"),

            ("FONTSIZE", (0, 0), (-1, -1), 10),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 9),

            ("TOPPADDING", (0, 0), (-1, -1), 9),

            ("VALIGN", (0, 0), (-1, -1), "TOP"),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F1F5F9")]),

            ("GRID", (0, 0), (-1, -1),
             0.5, colors.grey)

        ]))

        return table

    def generate_pdf(self):

        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()

        if not title:

            messagebox.showwarning(
                "Warning",
                "Enter a report title."
            )

            return

        if not author:

            messagebox.showwarning(
                "Warning",
                "Enter the author name."
            )

            return

        if not self.performance_data or not self.security_data:

            proceed = messagebox.askyesno(
                "Incomplete Test Data",
                "Some test results are unavailable.\n\n"
                "Generate a preliminary report anyway?"
            )

            if not proceed:
                return

        output_dir = BASE_DIR / "reports"
        output_dir.mkdir(exist_ok=True)

        output = filedialog.asksaveasfilename(
            title="Save PDF Report",
            initialdir=str(output_dir),
            initialfile="RSA_Security_Report.pdf",
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not output:
            return

        try:

            styles = getSampleStyleSheet()

            document = SimpleDocTemplate(
                output,
                pagesize=A4,
                rightMargin=50,
                leftMargin=50,
                topMargin=50,
                bottomMargin=50
            )

            story = []

            story.append(
                Paragraph(
                    escape(title),
                    styles["Title"]
                )
            )

            story.append(Spacer(1, 15))

            story.append(
                Paragraph(
                    f"Author: {escape(author)}",
                    styles["Normal"]
                )
            )

            story.append(
                Paragraph(
                    f"Date: {datetime.now():%d-%m-%Y %H:%M:%S}",
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "1. System Information",
                    styles["Heading2"]
                )
            )

            story.append(
                Paragraph(
                    "This application uses hybrid encryption "
                    "to protect multimedia files. RSA protects "
                    "the AES key, while AES-GCM encrypts and "
                    "authenticates the file content.",
                    styles["BodyText"]
                )
            )

            story.append(Spacer(1, 10))

            story.append(
                self.create_table([
                    ["Parameter", "Specification"],
                    ["RSA Key Size", "3072 bits"],
                    ["Encryption Algorithm", "AES-256-GCM"],
                    ["Hash Algorithm", "SHA-256"],
                    ["Maximum File Size", "10 MiB"],
                    ["Platform", "Python / Conda"],
                    ["Interface", "Tkinter"]
                ])
            )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "2. Supported Multimedia",
                    styles["Heading2"]
                )
            )

            story.append(
                self.create_table([
                    ["Media", "Example Format"],
                    ["Text", "TXT / Plain Text"],
                    ["Image", "JPG, PNG, BMP"],
                    ["Audio", "MP3, WAV"],
                    ["Document", "PDF, DOCX"],
                    ["Video", "MP4, AVI"]
                ])
            )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "3. Performance Testing",
                    styles["Heading2"]
                )
            )

            if self.performance_data:

                data = self.performance_data

                story.append(
                    self.create_table([
                        ["Parameter", "Result"],
                        [
                            "Filename",
                            Paragraph(
                                escape(data["filename"]),
                                styles["Normal"]
                            )
                        ],
                        [
                            "Original Size",
                            f"{data['original_size']:,} bytes"
                        ],
                        [
                            "Encrypted Size",
                            f"{data['encrypted_size']:,} bytes"
                        ],
                        [
                            "Decrypted Size",
                            f"{data['decrypted_size']:,} bytes"
                        ],
                        [
                            "Encryption Time",
                            f"{data['encryption_time']:.6f} s"
                        ],
                        [
                            "Decryption Time",
                            f"{data['decryption_time']:.6f} s"
                        ],
                        [
                            "Encryption Speed",
                            f"{data['encryption_speed']:.4f} MiB/s"
                        ],
                        [
                            "Decryption Speed",
                            f"{data['decryption_speed']:.4f} MiB/s"
                        ],
                        [
                            "Integrity",
                            "VALID" if data["integrity"]
                            else "INVALID"
                        ]
                    ])
                )

                story.append(Spacer(1, 10))

                story.append(
                    Paragraph(
                        "Original SHA-256: "
                        + escape(data["original_hash"]),
                        styles["BodyText"]
                    )
                )

                story.append(
                    Paragraph(
                        "Decrypted SHA-256: "
                        + escape(data["decrypted_hash"]),
                        styles["BodyText"]
                    )
                )

            else:

                story.append(
                    Paragraph(
                        "Performance testing has not been recorded.",
                        styles["Normal"]
                    )
                )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "4. Security Testing",
                    styles["Heading2"]
                )
            )

            if self.security_data:

                rows = [["Test Scenario", "Result"]]

                for name, passed in self.security_data["tests"].items():

                    rows.append([
                        name,
                        "PASS" if passed else "FAIL"
                    ])

                story.append(self.create_table(rows))

                story.append(Spacer(1, 10))

                story.append(
                    Paragraph(
                        f"Total Passed: "
                        f"{self.security_data['passed']}/"
                        f"{self.security_data['total']}",
                        styles["Normal"]
                    )
                )

            else:

                story.append(
                    Paragraph(
                        "Security testing has not been recorded.",
                        styles["Normal"]
                    )
                )

            story.append(Spacer(1, 20))

            story.append(
                Paragraph(
                    "5. Conclusion",
                    styles["Heading2"]
                )
            )

            if (
                self.performance_data
                and self.security_data
            ):

                success = (
                    self.performance_data["integrity"]
                    and self.security_data["passed"]
                    == self.security_data["total"]
                )

                conclusion = (
                    "All recorded test scenarios passed. "
                    "The tested file was successfully recovered "
                    "with matching SHA-256 hashes. These results "
                    "do not constitute a complete security audit."
                    if success else
                    "Some test scenarios failed. Further "
                    "evaluation and correction are required."
                )

            else:

                conclusion = (
                    "Testing is incomplete. This preliminary "
                    "report cannot establish the final "
                    "performance or security results."
                )

            story.append(
                Paragraph(
                    conclusion,
                    styles["BodyText"]
                )
            )

            document.build(story)

            self.refresh_preview()

            messagebox.showinfo(
                "Success",
                f"PDF report generated successfully!\n\n{output}"
            )

        except Exception as error:

            messagebox.showerror(
                "Report Error",
                str(error)
            )


# REPORT GENERATOR PREVIEW

if __name__ == "__main__":

    root = tk.Tk()

    root.title("Report Generator")
    root.geometry("1100x850")
    root.configure(bg="#0F172A")

    report = ReportGenerator(
        root,
        lambda page: root.destroy()
    )

    report.pack(fill="both", expand=True)

    root.mainloop()
