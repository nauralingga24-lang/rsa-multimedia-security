
import tkinter as tk
from tkinter import messagebox
from tkinter.scrolledtext import ScrolledText
from math import gcd, isqrt


class RSAVisual(tk.Frame):

    BG = "#0F172A"
    CARD = "#1E293B"
    PRIMARY = "#38BDF8"
    TEXT = "#F8FAFC"
    MUTED = "#94A3B8"
    SUCCESS = "#4ADE80"

    def __init__(self, parent, navigate):
        super().__init__(parent, bg=self.BG)

        self.navigate = navigate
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
            text="RSA Visualization",
            font=("Arial", 26, "bold"),
            bg=self.BG,
            fg=self.TEXT
        ).pack(anchor="w", pady=(20, 5))

        tk.Label(
            header,
            text="Learn RSA encryption step by step",
            font=("Arial", 12),
            bg=self.BG,
            fg=self.MUTED
        ).pack(anchor="w")

        form = tk.Frame(
            self,
            bg=self.CARD,
            padx=20,
            pady=20
        )

        form.pack(fill="x", padx=30, pady=10)

        self.p_entry = self.create_input(
            form, "Prime Number (p)", "61", 0
        )

        self.q_entry = self.create_input(
            form, "Prime Number (q)", "53", 1
        )

        self.e_entry = self.create_input(
            form, "Public Exponent (e)", "17", 2
        )

        self.message_entry = self.create_input(
            form, "Message", "HELLO RSA", 3
        )

        buttons = tk.Frame(form, bg=self.CARD)
        buttons.grid(
            row=4,
            column=0,
            columnspan=2,
            sticky="w",
            pady=15
        )

        tk.Button(
            buttons,
            text="Calculate RSA",
            bg=self.PRIMARY,
            fg=self.BG,
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            command=self.calculate_rsa
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Reset",
            bg="#94A3B8",
            fg=self.BG,
            font=("Arial", 11, "bold"),
            relief="flat",
            padx=20,
            pady=10,
            command=self.reset
        ).pack(side="left", padx=5)

        form.columnconfigure(1, weight=1)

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
            text="RSA Calculation Result",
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

    def create_input(
        self, parent, label, default, row
    ):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 12),
            bg=self.CARD,
            fg=self.TEXT
        ).grid(
            row=row,
            column=0,
            sticky="w",
            padx=10,
            pady=8
        )

        entry = tk.Entry(
            parent,
            font=("Arial", 12),
            bg=self.BG,
            fg="white",
            insertbackground="white",
            relief="flat"
        )

        entry.grid(
            row=row,
            column=1,
            sticky="ew",
            padx=10,
            pady=8,
            ipady=7
        )

        entry.insert(0, default)

        return entry

    @staticmethod
    def is_prime(number):

        if number < 2:
            return False

        for i in range(2, isqrt(number) + 1):
            if number % i == 0:
                return False

        return True

    def calculate_rsa(self):

        try:

            p = int(self.p_entry.get())
            q = int(self.q_entry.get())
            e = int(self.e_entry.get())
            message = self.message_entry.get()

            if not (2 <= p <= 1000000 and
                    2 <= q <= 1000000):
                raise ValueError(
                    "Prime numbers must be between "
                    "2 and 1,000,000."
                )

            if not self.is_prime(p):
                raise ValueError("p must be a prime number.")

            if not self.is_prime(q):
                raise ValueError("q must be a prime number.")

            if p == q:
                raise ValueError("p and q must be different.")

            n = p * q
            phi = (p - 1) * (q - 1)

            if not 1 < e < phi:
                raise ValueError(
                    "e must be between 1 and phi(n)."
                )

            if gcd(e, phi) != 1:
                raise ValueError(
                    "e and phi(n) must be coprime."
                )

            if not message:
                raise ValueError("Enter a message.")

            d = pow(e, -1, phi)

            plaintext = [
                ord(character)
                for character in message
            ]

            if any(value >= n for value in plaintext):
                raise ValueError(
                    "Modulus n is too small for this message."
                )

            ciphertext = [
                pow(value, e, n)
                for value in plaintext
            ]

            decrypted = [
                pow(value, d, n)
                for value in ciphertext
            ]

            decrypted_message = "".join(
                chr(value) for value in decrypted
            )

            lines = [
                "=" * 55,
                "RSA VISUALIZATION RESULT",
                "=" * 55,
                "",
                "STEP 1 - SELECT PRIME NUMBERS",
                f"p = {p}",
                f"q = {q}",
                "",
                "STEP 2 - CALCULATE MODULUS",
                f"n = p x q",
                f"n = {p} x {q}",
                f"n = {n}",
                "",
                "STEP 3 - EULER TOTIENT",
                "phi(n) = (p - 1) x (q - 1)",
                f"phi(n) = {phi}",
                "",
                "STEP 4 - PUBLIC EXPONENT",
                f"e = {e}",
                f"GCD(e, phi) = {gcd(e, phi)}",
                "",
                "STEP 5 - PRIVATE EXPONENT",
                "d = modular inverse of e",
                f"d = {d}",
                f"(e x d) mod phi = {(e * d) % phi}",
                "",
                "STEP 6 - RSA KEY PAIR",
                f"Public Key  : ({e}, {n})",
                f"Private Key : ({d}, {n})",
                "",
                "STEP 7 - PLAINTEXT",
                f"Message: {message}",
                f"Character Codes: {plaintext}",
                "",
                "STEP 8 - ENCRYPTION",
                "Formula: C = M^e mod n"
            ]

            for character, m, c in zip(
                message, plaintext, ciphertext
            ):
                lines.append(
                    f"{character!r}: "
                    f"{m}^{e} mod {n} = {c}"
                )

            lines.extend([
                "",
                f"Ciphertext: {ciphertext}",
                "",
                "STEP 9 - DECRYPTION",
                "Formula: M = C^d mod n"
            ])

            for c, m in zip(ciphertext, decrypted):
                lines.append(
                    f"{c}^{d} mod {n} = {m}"
                )

            lines.extend([
                "",
                f"Decrypted Message: {decrypted_message}",
                "",
                "=" * 55,
                "STATUS: SUCCESS"
                if message == decrypted_message
                else "STATUS: FAILED",
                "=" * 55
            ])

            self.show_result("\n".join(lines))

        except Exception as error:

            messagebox.showerror(
                "RSA Calculation Error",
                str(error)
            )

    def show_result(self, text):

        self.result.config(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("1.0", text)
        self.result.config(state="disabled")

    def reset(self):

        entries = [
            (self.p_entry, "61"),
            (self.q_entry, "53"),
            (self.e_entry, "17"),
            (self.message_entry, "HELLO RSA")
        ]

        for entry, value in entries:

            entry.delete(0, "end")
            entry.insert(0, value)

        self.show_result("")


# RSA VISUALIZATION PREVIEW

if __name__ == "__main__":

    root = tk.Tk()

    root.title("RSA Visualization")
    root.geometry("1100x850")
    root.configure(bg="#0F172A")

    visual = RSAVisual(
        root,
        lambda page: root.destroy()
    )

    visual.pack(fill="both", expand=True)

    root.mainloop()
