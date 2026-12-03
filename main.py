
import tkinter as tk
from tkinter import messagebox

from dashboard import Dashboard
from media_workspace import MediaWorkspace
from rsa_visual import RSAVisual
from performance import PerformanceTesting
from security_test import SecurityTesting
from report import ReportGenerator


class RSAMultimediaApp(tk.Tk):

    BG = "#0F172A"

    def __init__(self):

        super().__init__()

        self.title("RSA Multimedia Security")
        self.geometry("1200x850")
        self.minsize(1000, 700)
        self.configure(bg=self.BG)

        self.current_page = None
        self.current_page_name = None

        self.performance_data = None
        self.security_data = None

        self.container = tk.Frame(
            self,
            bg=self.BG
        )

        self.container.pack(
            fill="both",
            expand=True
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self.close_app
        )

        self.navigate("dashboard")

    def save_page_data(self):

        if self.current_page is None:
            return

        if self.current_page_name == "performance":

            result = getattr(
                self.current_page,
                "last_result",
                None
            )

            if result is not None:
                self.performance_data = result

        elif self.current_page_name == "security":

            result = getattr(
                self.current_page,
                "last_result",
                None
            )

            if result is not None:
                self.security_data = result

    def navigate(self, page):

        if page == "exit":
            self.close_app()
            return

        self.save_page_data()

        try:

            if page == "dashboard":

                new_page = Dashboard(
                    self.container,
                    self.navigate
                )

            elif page in [
                "text",
                "image",
                "audio",
                "document",
                "video"
            ]:

                new_page = MediaWorkspace(
                    self.container,
                    self.navigate,
                    mode=page
                )

            elif page == "visual":

                new_page = RSAVisual(
                    self.container,
                    self.navigate
                )

            elif page == "performance":

                new_page = PerformanceTesting(
                    self.container,
                    self.navigate
                )

            elif page == "security":

                new_page = SecurityTesting(
                    self.container,
                    self.navigate
                )

            elif page == "report":

                new_page = ReportGenerator(
                    self.container,
                    self.navigate,
                    performance_data=self.performance_data,
                    security_data=self.security_data
                )

            else:

                messagebox.showerror(
                    "Navigation Error",
                    f"Page '{page}' was not found."
                )

                return

            if self.current_page is not None:
                self.current_page.destroy()

            self.current_page = new_page
            self.current_page_name = page

            self.current_page.pack(
                fill="both",
                expand=True
            )

        except Exception as error:

            messagebox.showerror(
                "Application Error",
                str(error)
            )

    def close_app(self):

        confirm = messagebox.askyesno(
            "Exit Application",
            "Are you sure you want to exit?"
        )

        if confirm:
            self.destroy()


def main():

    app = RSAMultimediaApp()
    app.mainloop()


if __name__ == "__main__":

    main()
