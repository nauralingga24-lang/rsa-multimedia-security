
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from pathlib import Path

from crypto_engine import CryptoEngine, BASE_DIR, MAX_FILE_SIZE


class MediaWorkspace(tk.Frame):

    BG = "#0F172A"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    SUCCESS = "#4ADE80"

    FILE_TYPES = {
        "image": [
            ("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif")
        ],
        "audio": [
            ("Audio Files", "*.mp3 *.wav *.ogg *.flac")
        ],
        "document": [
            ("PDF Files", "*.pdf"),
            ("Documents", "*.docx *.txt *.xlsx *.pptx")
        ],
        "video": [
            ("Video Files", "*.mp4 *.avi *.mkv *.mov")
        ]
    }

    def __init__(self, parent, navigate, mode="text"):
        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
        self.mode = mode
        self.engine = CryptoEngine()
        self.selected_file = None
        self.last_result = None

        self.create_header()

        if self.mode == "text":
            self.create_text_workspace()
        else:
            self.create_file_workspace()

        self.create_log()

    def create_header(self):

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
            text=f"{self.mode.title()} Encryption & Decryption",
            font=("Arial", 25, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w", pady=(20, 5))

        tk.Label(
            header,
            text="RSA-3072 + AES-256-GCM | Maximum 10 MiB",
            font=("Arial", 11),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w")

    def create_button(self, parent, text, command, color=None):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color or self.PRIMARY,
            fg="#0F172A",
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=15,
            pady=10,
            cursor="hand2"
        )

    def create_text_workspace(self):

        container = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=20
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        tk.Label(
            container,
            text="Input Text / Encrypted Text",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w")

        self.input_text = ScrolledText(
            container,
            height=7,
            bg="#0F172A",
            fg="white",
            insertbackground="white",
            wrap="word",
            font=("Arial", 11)
        )

        self.input_text.pack(fill="both", expand=True, pady=10)

        buttons = tk.Frame(container, bg=self.CARD)
        buttons.pack(fill="x", pady=5)

        self.create_button(
            buttons,
            "Encrypt Text",
            self.encrypt_text
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Decrypt Text",
            self.decrypt_text,
            self.SUCCESS
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Clear",
            self.clear_text,
            "#94A3B8"
        ).pack(side="left", padx=5)

        tk.Label(
            container,
            text="Output Result",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w", pady=(15, 5))

        self.output_text = ScrolledText(
            container,
            height=7,
            bg="#0F172A",
            fg="white",
            insertbackground="white",
            wrap="word",
            font=("Arial", 11)
        )

        self.output_text.pack(fill="both", expand=True, pady=5)

        actions = tk.Frame(container, bg=self.CARD)
        actions.pack(fill="x", pady=10)

        self.create_button(
            actions,
            "Copy Result",
            self.copy_result
        ).pack(side="left", padx=5)

        self.create_button(
            actions,
            "Use Result as Input",
            self.use_result
        ).pack(side="left", padx=5)

    def create_file_workspace(self):

        container = tk.Frame(
            self,
            bg=self.CARD,
            padx=25,
            pady=25
        )

        container.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=10
        )

        tk.Label(
            container,
            text=f"Select {self.mode.title()} File",
            font=("Arial", 17, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w")

        self.file_label = tk.Label(
            container,
            text="No file selected",
            font=("Arial", 12),
            bg=self.CARD,
            fg=self.MUTED,
            wraplength=700,
            justify="left"
        )

        self.file_label.pack(anchor="w", pady=20)

        self.create_button(
            container,
            "Browse Original File",
            self.select_file
        ).pack(anchor="w", pady=5)

        self.create_button(
            container,
            "Browse Encrypted File",
            self.select_encrypted_file,
            "#94A3B8"
        ).pack(anchor="w", pady=5)

        self.file_info = tk.Label(
            container,
            text="File information will appear here.",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Arial", 11),
            justify="left",
            wraplength=700
        )

        self.file_info.pack(anchor="w", pady=20)

        buttons = tk.Frame(container, bg=self.CARD)
        buttons.pack(fill="x", pady=10)

        self.create_button(
            buttons,
            "Encrypt File",
            self.encrypt_file
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Decrypt File",
            self.decrypt_file,
            self.SUCCESS
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Reset",
            self.reset_file,
            "#94A3B8"
        ).pack(side="left", padx=5)

        tk.Label(
            container,
            text=(
                "Original files will not be overwritten.\n"
                "Encrypted files use the .rsa extension."
            ),
            bg=self.CARD,
            fg=self.MUTED,
            justify="left",
            font=("Arial", 11)
        ).pack(anchor="w", pady=20)

    def create_log(self):

        frame = tk.Frame(
            self,
            bg=self.CARD,
            padx=15,
            pady=15
        )

        frame.pack(fill="x", padx=30, pady=(5, 20))

        tk.Label(
            frame,
            text="Activity Log",
            bg=self.CARD,
            fg=self.TEXT,
            font=("Arial", 12, "bold")
        ).pack(anchor="w")

        self.log = ScrolledText(
            frame,
            height=6,
            bg="#0F172A",
            fg=self.SUCCESS,
            font=("Courier", 10),
            state="disabled"
        )

        self.log.pack(fill="x", pady=8)

        self.write_log("Workspace ready.")

    def write_log(self, message):

        self.log.config(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def check_keys(self, decrypt=False):

        path = (
            self.engine.private_key_path
            if decrypt
            else self.engine.public_key_path
        )

        if not path.exists():

            messagebox.showwarning(
                "RSA Keys",
                "Generate RSA keys from the dashboard first."
            )

            return False

        return True

    def get_password(self):

        return simpledialog.askstring(
            "Private Key Password",
            "Enter your private key password:",
            show="*",
            parent=self
        )

    def set_output(self, result):

        self.output_text.delete("1.0", "end")
        self.output_text.insert("1.0", result)

    def encrypt_text(self):

        if not self.check_keys():
            return

        text = self.input_text.get("1.0", "end-1c")

        if not text:

            messagebox.showwarning(
                "Warning",
                "Enter text first."
            )

            return

        try:

            result, elapsed = self.engine.encrypt_text(text)

            self.set_output(result)

            self.write_log("Text encryption successful.")
            self.write_log(f"Time: {elapsed:.6f} seconds")

        except Exception as error:

            messagebox.showerror("Error", str(error))
            self.write_log(f"Encryption failed: {error}")

    def decrypt_text(self):

        if not self.check_keys(decrypt=True):
            return

        text = self.input_text.get("1.0", "end-1c").strip()

        if not text:
            messagebox.showwarning("Warning", "Enter encrypted text.")
            return

        password = self.get_password()

        if password is None:
            return

        try:

            result, elapsed = self.engine.decrypt_text(
                text,
                password
            )

            self.set_output(result)

            self.write_log("Text decryption successful.")
            self.write_log(f"Time: {elapsed:.6f} seconds")

        except Exception as error:

            messagebox.showerror(
                "Decryption Failed",
                "Check the password, private key, or encrypted data."
            )

            self.write_log(
                f"Decryption failed: {type(error).__name__}"
            )

    def clear_text(self):

        self.input_text.delete("1.0", "end")
        self.output_text.delete("1.0", "end")
        self.write_log("Text fields cleared.")

    def copy_result(self):

        result = self.output_text.get("1.0", "end-1c")

        if result:

            self.clipboard_clear()
            self.clipboard_append(result)
            self.write_log("Result copied to clipboard.")

    def use_result(self):

        result = self.output_text.get("1.0", "end-1c")

        self.input_text.delete("1.0", "end")
        self.input_text.insert("1.0", result)

        self.write_log("Output moved to input.")

    def select_file(self):

        path = filedialog.askopenfilename(
            title="Select Original File",
            filetypes=self.FILE_TYPES[self.mode]
        )

        if not path:
            return

        file = Path(path)

        if file.stat().st_size > MAX_FILE_SIZE:

            messagebox.showerror(
                "File Too Large",
                "Maximum original file size is 10 MiB."
            )

            return

        self.selected_file = file
        self.show_file_info(file, "Original File")

    def select_encrypted_file(self):

        path = filedialog.askopenfilename(
            title="Select Encrypted File",
            filetypes=[("RSA Encrypted File", "*.rsa")]
        )

        if path:

            self.selected_file = Path(path)

            self.show_file_info(
                self.selected_file,
                "Encrypted File"
            )

    def show_file_info(self, file, file_type):

        size = file.stat().st_size

        self.file_label.config(
            text=str(file),
            fg=self.PRIMARY
        )

        self.file_info.config(
            text=(
                f"Name: {file.name}\n"
                f"Type: {file_type}\n"
                f"Extension: {file.suffix}\n"
                f"Size: {size / 1024:.2f} KiB\n"
                f"Size: {size / (1024 * 1024):.4f} MiB"
            )
        )

        self.write_log(f"Selected: {file.name}")

    def encrypt_file(self):

        if not self.check_keys():
            return

        if self.selected_file is None:

            messagebox.showwarning(
                "Warning",
                "Select an original file first."
            )

            return

        if self.selected_file.suffix.lower() == ".rsa":

            messagebox.showwarning(
                "Warning",
                "Select an original file, not an encrypted file."
            )

            return

        output_dir = BASE_DIR / "encrypted"
        output_dir.mkdir(exist_ok=True)

        output = filedialog.asksaveasfilename(
            title="Save Encrypted File",
            initialdir=str(output_dir),
            initialfile=self.selected_file.name + ".rsa",
            defaultextension=".rsa",
            filetypes=[("RSA Encrypted File", "*.rsa")]
        )

        if not output:
            return

        try:

            result = self.engine.encrypt_file(
                self.selected_file,
                output
            )

            self.last_result = result

            self.write_log("File encryption successful.")
            self.write_log(f"Output: {result['output']}")
            self.write_log(f"SHA-256: {result['sha256']}")
            self.write_log(f"Time: {result['time']:.6f} seconds")

            messagebox.showinfo(
                "Success",
                "File encrypted successfully!\n\n"
                f"Saved to:\n{output}"
            )

        except Exception as error:

            messagebox.showerror("Error", str(error))
            self.write_log(f"Encryption failed: {error}")

    def decrypt_file(self):

        if not self.check_keys(decrypt=True):
            return

        if self.selected_file is None:

            messagebox.showwarning(
                "Warning",
                "Select an encrypted file first."
            )

            return

        if self.selected_file.suffix.lower() != ".rsa":

            messagebox.showwarning(
                "Warning",
                "Select a .rsa encrypted file."
            )

            return

        password = self.get_password()

        if password is None:
            return

        output_dir = BASE_DIR / "decrypted"
        output_dir.mkdir(exist_ok=True)

        original_name = self.selected_file.stem

        output = filedialog.asksaveasfilename(
            title="Save Decrypted File",
            initialdir=str(output_dir),
            initialfile=original_name
        )

        if not output:
            return

        try:

            result = self.engine.decrypt_file(
                self.selected_file,
                output,
                password
            )

            self.last_result = result

            self.write_log("File decryption successful.")
            self.write_log("Integrity: VALID")
            self.write_log(f"SHA-256: {result['sha256']}")
            self.write_log(f"Time: {result['time']:.6f} seconds")
            self.write_log(f"Output: {result['output']}")

            messagebox.showinfo(
                "Success",
                "File decrypted successfully!\n\n"
                "Integrity: VALID\n\n"
                f"Saved to:\n{output}"
            )

        except Exception as error:

            messagebox.showerror(
                "Decryption Failed",
                "Check the password, private key, "
                "encrypted file, or output location."
            )

            self.write_log(
                f"Decryption failed: {type(error).__name__}"
            )

    def reset_file(self):

        self.selected_file = None
        self.last_result = None

        self.file_label.config(
            text="No file selected",
            fg=self.MUTED
        )

        self.file_info.config(
            text="File information will appear here."
        )

        self.write_log("File selection reset.")


# WORKSPACE PREVIEW

if __name__ == "__main__":

    import sys

    mode = sys.argv[1] if len(sys.argv) > 1 else "text"

    if mode not in ("text", "image", "audio", "document", "video"):
        raise ValueError("Invalid workspace mode.")

    root = tk.Tk()

    root.title("RSA Multimedia Security")
    root.geometry("1100x850")
    root.configure(bg="#0F172A")

    workspace = MediaWorkspace(
        root,
        lambda page: root.destroy(),
        mode
    )

    workspace.pack(fill="both", expand=True)

    root.mainloop()
