
import tkinter as tk
from tkinter import messagebox, simpledialog
from crypto_engine import CryptoEngine


class Dashboard(tk.Frame):

    BG = "#0F172A"
    SIDEBAR = "#111827"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"

    def __init__(self, parent, navigate):
        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
        self.engine = CryptoEngine()

        self.create_sidebar()
        self.create_content()

    def create_sidebar(self):

        sidebar = tk.Frame(
            self,
            bg=self.SIDEBAR,
            width=230
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="RSA SECURITY",
            font=("Arial", 18, "bold"),
            bg=self.SIDEBAR,
            fg=self.PRIMARY
        ).pack(pady=(30, 5))

        tk.Label(
            sidebar,
            text="Multimedia Security",
            font=("Arial", 11),
            bg=self.SIDEBAR,
            fg=self.MUTED
        ).pack(pady=(0, 30))

        menus = [
            ("Dashboard", "dashboard"),
            ("Text Encryption", "text"),
            ("Image Encryption", "image"),
            ("Audio Encryption", "audio"),
            ("Document Encryption", "document"),
            ("Video Encryption", "video"),
            ("RSA Visualization", "visual"),
            ("Performance Testing", "performance"),
            ("Security Testing", "security"),
            ("Report Generator", "report")
        ]

        for title, page in menus:

            tk.Button(
                sidebar,
                text=title,
                font=("Arial", 11),
                bg=self.SIDEBAR,
                fg=self.TEXT,
                activebackground=self.CARD,
                activeforeground=self.PRIMARY,
                relief="flat",
                bd=0,
                anchor="w",
                padx=20,
                pady=12,
                cursor="hand2",
                command=lambda p=page: self.navigate(p)
            ).pack(fill="x", padx=10, pady=2)

        tk.Button(
            sidebar,
            text="Exit Application",
            font=("Arial", 11, "bold"),
            bg="#991B1B",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.exit_app
        ).pack(side="bottom", fill="x", padx=20, pady=20)

    def create_content(self):

        content = tk.Frame(self, bg=self.BG)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        tk.Label(
            content,
            text="RSA Multimedia Security",
            font=("Arial", 27, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w")

        tk.Label(
            content,
            text="Hybrid Encryption and Decryption System",
            font=("Arial", 13),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w", pady=(5, 20))

        # RSA KEY MANAGEMENT

        key_frame = tk.Frame(
            content,
            bg=self.CARD,
            padx=20,
            pady=15
        )

        key_frame.pack(fill="x", pady=(0, 20))

        tk.Label(
            key_frame,
            text="RSA Key Management",
            font=("Arial", 16, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        self.key_status = tk.Label(
            key_frame,
            text="",
            font=("Arial", 11),
            bg=self.CARD
        )

        self.key_status.pack(anchor="w", pady=8)

        self.update_key_status()

        tk.Button(
            key_frame,
            text="Generate RSA Keys",
            font=("Arial", 11, "bold"),
            bg=self.PRIMARY,
            fg=self.BG,
            relief="flat",
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.generate_keys
        ).pack(anchor="w")

        # FEATURE CARDS

        cards = tk.Frame(content, bg=self.BG)
        cards.pack(fill="both", expand=True)

        features = [
            (
                "Text",
                "Encrypt and decrypt text messages.",
                "text"
            ),
            (
                "Image",
                "Secure JPG, PNG and other images.",
                "image"
            ),
            (
                "Audio",
                "Secure MP3, WAV and audio files.",
                "audio"
            ),
            (
                "Document",
                "Secure PDF and document files.",
                "document"
            ),
            (
                "Video",
                "Secure MP4 and video files.",
                "video"
            ),
            (
                "RSA Visualization",
                "Learn RSA mathematical operations.",
                "visual"
            ),
            (
                "Performance",
                "Measure encryption and decryption speed.",
                "performance"
            ),
            (
                "Security Testing",
                "Verify integrity and data security.",
                "security"
            ),
            (
                "Report Generator",
                "Export testing results to PDF.",
                "report"
            )
        ]

        for index, feature in enumerate(features):

            title, description, page = feature

            row = index // 3
            column = index % 3

            self.create_card(
                cards,
                title,
                description,
                page,
                row,
                column
            )

        for i in range(3):
            cards.columnconfigure(i, weight=1)
            cards.rowconfigure(i, weight=1)

        tk.Label(
            content,
            text=(
                "RSA-3072 | AES-256-GCM | SHA-256 "
                "| Maximum File Size: 10 MiB"
            ),
            font=("Arial", 10),
            bg=self.BG,
            fg=self.MUTED
        ).pack(pady=(15, 0))

    def create_card(
        self,
        parent,
        title,
        description,
        page,
        row,
        column
    ):

        card = tk.Frame(
            parent,
            bg=self.CARD,
            padx=15,
            pady=15
        )

        card.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=6,
            pady=6
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.PRIMARY
        ).pack(anchor="w")

        tk.Label(
            card,
            text=description,
            font=("Arial", 10),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=200,
            justify="left"
        ).pack(anchor="w", pady=10)

        tk.Button(
            card,
            text="Open Module",
            font=("Arial", 10, "bold"),
            bg="#334155",
            fg=self.TEXT,
            activebackground=self.PRIMARY,
            relief="flat",
            cursor="hand2",
            command=lambda: self.navigate(page)
        ).pack(side="bottom", anchor="w", pady=(5, 0))

    def update_key_status(self):

        public_exists = self.engine.public_key_path.exists()
        private_exists = self.engine.private_key_path.exists()

        if public_exists and private_exists:

            self.key_status.config(
                text="RSA key pair available (3072-bit)",
                fg="#4ADE80"
            )

        elif public_exists or private_exists:

            self.key_status.config(
                text="Incomplete RSA key pair",
                fg="#F87171"
            )

        else:

            self.key_status.config(
                text="RSA keys have not been generated",
                fg="#FBBF24"
            )

    def generate_keys(self):

        if (
            self.engine.public_key_path.exists()
            or self.engine.private_key_path.exists()
        ):

            messagebox.showwarning(
                "Warning",
                "RSA keys already exist. "
                "Existing keys will not be overwritten."
            )

            return

        password = simpledialog.askstring(
            "Private Key Password",
            "Enter a password to protect your private key:",
            show="*",
            parent=self
        )

        if password is None:
            return

        if len(password) < 8:

            messagebox.showwarning(
                "Warning",
                "Password must contain at least 8 characters."
            )

            return

        confirm = simpledialog.askstring(
            "Confirm Password",
            "Enter your password again:",
            show="*",
            parent=self
        )

        if password != confirm:

            messagebox.showerror(
                "Error",
                "Passwords do not match."
            )

            return

        try:

            self.engine.generate_keys(password)
            self.update_key_status()

            messagebox.showinfo(
                "Success",
                "RSA-3072 key pair generated successfully!"
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )

    def exit_app(self):

        if messagebox.askyesno(
            "Exit",
            "Are you sure you want to exit?"
        ):

            self.winfo_toplevel().destroy()


# DASHBOARD PREVIEW

if __name__ == "__main__":

    root = tk.Tk()

    root.title("RSA Multimedia Security")
    root.geometry("1200x850")
    root.minsize(1050, 750)
    root.configure(bg="#0F172A")

    def preview_navigation(page):

        if page != "dashboard":

            messagebox.showinfo(
                "Module Preview",
                f"Module: {page}\n"
                "This module is under development."
            )

    dashboard = Dashboard(
        root,
        preview_navigation
    )

    dashboard.pack(fill="both", expand=True)

    root.mainloop()
