
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib

from crypto_engine import CryptoEngine, MAX_FILE_SIZE


class SecurityTesting(tk.Frame):

    BG = "#0F172A"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    SUCCESS = "#4ADE80"
    DANGER = "#EF4444"

    def __init__(self, parent, navigate):
        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
        self.engine = CryptoEngine()
        self.selected_file = None
        self.last_result = None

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
            text="Security Testing",
            font=("Arial", 26, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w", pady=(20, 5))

        tk.Label(
            header,
            text="Verify encryption security and file integrity",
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

        self.file_label.pack(anchor="w", pady=10)

        buttons = tk.Frame(control, bg=self.CARD)
        buttons.pack(fill="x", pady=10)

        self.create_button(
            buttons,
            "Browse File",
            self.select_file
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Run Security Test",
            self.run_test,
            self.SUCCESS
        ).pack(side="left", padx=5)

        self.create_button(
            buttons,
            "Reset",
            self.reset,
            "#94A3B8"
        ).pack(side="left", padx=5)

        tests_frame = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=15
        )

        tests_frame.pack(fill="x", padx=30, pady=10)

        tk.Label(
            tests_frame,
            text="Security Test Scenarios",
            font=("Arial", 15, "bold"),
            bg=self.CARD,
            fg=self.TEXT
        ).pack(anchor="w", pady=(0, 10))

        self.status_labels = {}

        tests = [
            "Integrity Test",
            "Wrong Password Test",
            "Tampering Test",
            "File Size Validation",
            "Randomness Test"
        ]

        for test in tests:

            row = tk.Frame(tests_frame, bg=self.CARD)
            row.pack(fill="x", pady=5)

            tk.Label(
                row,
                text=test,
                font=("Arial", 12),
                bg=self.CARD,
                fg=self.TEXT
            ).pack(side="left")

            status = tk.Label(
                row,
                text="WAITING",
                font=("Arial", 11, "bold"),
                bg=self.CARD,
                fg=self.MUTED
            )

            status.pack(side="right")

            self.status_labels[test] = status

        result_frame = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=15
        )

        result_frame.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(10, 20)
        )

        tk.Label(
            result_frame,
            text="Security Test Result",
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
            state="disabled"
        )

        self.result.pack(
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

    def select_file(self):

        path = filedialog.askopenfilename(
            title="Select File for Security Testing",
            filetypes=[("All Files", "*")]
        )

        if not path:
            return

        file = Path(path)

        if not 0 < file.stat().st_size <= MAX_FILE_SIZE:

            messagebox.showerror(
                "Invalid File",
                "Select a non-empty file up to 10 MiB."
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

    def update_status(self, test, passed):

        self.status_labels[test].config(
            text="PASS" if passed else "FAIL",
            fg=self.SUCCESS if passed else self.DANGER
        )

        self.update_idletasks()

    def write_result(self, message):

        self.result.config(state="normal")
        self.result.insert("end", message + "\n")
        self.result.see("end")
        self.result.config(state="disabled")

        self.update_idletasks()

    def clear_result(self):

        self.result.config(state="normal")
        self.result.delete("1.0", "end")
        self.result.config(state="disabled")

        for label in self.status_labels.values():

            label.config(
                text="WAITING",
                fg=self.MUTED
            )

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

        self.clear_result()
        self.last_result = None

        results = {}

        try:

            original = self.selected_file

            self.write_result("=" * 50)
            self.write_result("SECURITY TEST REPORT")
            self.write_result("=" * 50)
            self.write_result(f"File: {original.name}")
            self.write_result("")

            with TemporaryDirectory(
                prefix="rsa_security_"
            ) as temp:

                temp = Path(temp)

                encrypted = temp / "encrypted.rsa"
                encrypted_second = temp / "second.rsa"
                decrypted = temp / "decrypted_file"

                self.engine.encrypt_file(
                    original,
                    encrypted
                )

                self.engine.decrypt_file(
                    encrypted,
                    decrypted,
                    password
                )

                # TEST 1 - INTEGRITY

                original_hash = self.calculate_hash(
                    original
                )

                decrypted_hash = self.calculate_hash(
                    decrypted
                )

                integrity = (
                    original_hash == decrypted_hash
                )

                results["Integrity Test"] = integrity

                self.update_status(
                    "Integrity Test",
                    integrity
                )

                self.write_result("TEST 1 - INTEGRITY")
                self.write_result(
                    f"Original SHA-256: {original_hash}"
                )
                self.write_result(
                    f"Decrypted SHA-256: {decrypted_hash}"
                )
                self.write_result(
                    f"Result: {'PASS' if integrity else 'FAIL'}"
                )
                self.write_result("")

                # TEST 2 - WRONG PASSWORD

                wrong_password = password + "_WRONG"
                wrong_output = temp / "wrong_password"

                try:

                    self.engine.decrypt_file(
                        encrypted,
                        wrong_output,
                        wrong_password
                    )

                    wrong_password_test = False

                except (ValueError, TypeError):

                    wrong_password_test = (
                        not wrong_output.exists()
                    )

                results["Wrong Password Test"] = (
                    wrong_password_test
                )

                self.update_status(
                    "Wrong Password Test",
                    wrong_password_test
                )

                self.write_result(
                    "TEST 2 - WRONG PASSWORD"
                )

                self.write_result(
                    "Result: PASS - Invalid password rejected"
                    if wrong_password_test
                    else "Result: FAIL"
                )

                self.write_result("")

                # TEST 3 - TAMPERING

                tampered = temp / "tampered.rsa"

                data = bytearray(
                    encrypted.read_bytes()
                )

                data[-1] ^= 1

                tampered.write_bytes(data)

                tampered_output = temp / "tampered_output"

                from cryptography.exceptions import InvalidTag

                try:

                    self.engine.decrypt_file(
                        tampered,
                        tampered_output,
                        password
                    )

                    tampering_test = False

                except (InvalidTag, ValueError):

                    tampering_test = (
                        not tampered_output.exists()
                    )

                results["Tampering Test"] = tampering_test

                self.update_status(
                    "Tampering Test",
                    tampering_test
                )

                self.write_result("TEST 3 - TAMPERING")

                self.write_result(
                    "Result: PASS - Modified file rejected"
                    if tampering_test
                    else "Result: FAIL"
                )

                self.write_result("")

                # TEST 4 - FILE SIZE VALIDATION

                oversized = temp / "oversized.bin"
                oversized_output = temp / "oversized.rsa"

                with open(oversized, "wb") as file:

                    file.truncate(MAX_FILE_SIZE + 1)

                try:

                    self.engine.encrypt_file(
                        oversized,
                        oversized_output
                    )

                    size_test = False

                except ValueError:

                    size_test = (
                        not oversized_output.exists()
                    )

                results["File Size Validation"] = size_test

                self.update_status(
                    "File Size Validation",
                    size_test
                )

                self.write_result(
                    "TEST 4 - FILE SIZE VALIDATION"
                )

                self.write_result(
                    "Result: PASS - Oversized file rejected"
                    if size_test
                    else "Result: FAIL"
                )

                self.write_result("")

                # TEST 5 - RANDOMNESS

                self.engine.encrypt_file(
                    original,
                    encrypted_second
                )

                first_hash = self.calculate_hash(
                    encrypted
                )

                second_hash = self.calculate_hash(
                    encrypted_second
                )

                randomness_test = (
                    first_hash != second_hash
                )

                results["Randomness Test"] = randomness_test

                self.update_status(
                    "Randomness Test",
                    randomness_test
                )

                self.write_result("TEST 5 - RANDOMNESS")

                self.write_result(
                    f"First ciphertext: {first_hash}"
                )

                self.write_result(
                    f"Second ciphertext: {second_hash}"
                )

                self.write_result(
                    "Result: PASS - Ciphertexts are different"
                    if randomness_test
                    else "Result: FAIL"
                )

                self.write_result("")

            passed = sum(results.values())
            total = len(results)

            self.last_result = {
                "filename": original.name,
                "tests": results,
                "passed": passed,
                "total": total
            }

            self.write_result("=" * 50)
            self.write_result(
                f"TOTAL PASSED: {passed}/{total}"
            )

            self.write_result(
                "STATUS: SUCCESS"
                if passed == total
                else "STATUS: FAILED"
            )

            self.write_result("=" * 50)

            messagebox.showinfo(
                "Security Testing",
                f"Testing completed.\n\n"
                f"Passed: {passed}/{total}"
            )

        except Exception as error:

            self.last_result = None

            self.write_result(
                f"\nTESTING ERROR: {error}"
            )

            messagebox.showerror(
                "Security Test Error",
                str(error)
            )

    def reset(self):

        self.selected_file = None
        self.last_result = None

        self.file_label.config(
            text="No file selected",
            fg=self.MUTED
        )

        self.clear_result()


# SECURITY TESTING PREVIEW

if __name__ == "__main__":

    root = tk.Tk()

    root.title("Security Testing")
    root.geometry("1100x850")
    root.configure(bg="#0F172A")

    security = SecurityTesting(
        root,
        lambda page: root.destroy()
    )

    security.pack(fill="both", expand=True)

    root.mainloop()
