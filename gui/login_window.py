"""
gui/login_window.py
--------------------
The login screen for the Household Waste Collection Tracker.

This module ONLY builds and wires up tkinter widgets. All actual
decision-making (is this password correct? does this user exist?)
happens in auth.py. The GUI calls those functions and reacts to
the result -- it does not contain business logic itself.
"""

import tkinter as tk
from tkinter import messagebox

import auth


class LoginWindow:
    """
    Builds the login window. When login succeeds, calls
    `on_login_success(username)` so the caller (main.py) can close
    this window and open the dashboard.
    """

    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success

        self.root.title("Waste Tracker - Login")
        self.root.geometry("380x320")
        self.root.resizable(False, False)
        self.root.configure(bg="#f2f2f2")

        self._build_widgets()

    # -----------------------------------------------------------
    # WIDGET CONSTRUCTION
    # -----------------------------------------------------------
    def _build_widgets(self):
        title_label = tk.Label(
            self.root, text="Household Waste Collection Tracker",
            font=("Arial", 13, "bold"), bg="#f2f2f2", wraplength=320
        )
        title_label.pack(pady=(20, 5))

        subtitle_label = tk.Label(
            self.root, text="Please log in to continue",
            font=("Arial", 10), bg="#f2f2f2", fg="#555555"
        )
        subtitle_label.pack(pady=(0, 15))

        form_frame = tk.Frame(self.root, bg="#f2f2f2")
        form_frame.pack(pady=5)

        # Username field
        tk.Label(form_frame, text="Username:", bg="#f2f2f2",
                 font=("Arial", 10), anchor="w").grid(row=0, column=0, sticky="w", pady=6)
        self.username_entry = tk.Entry(form_frame, width=28, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, pady=6, padx=(8, 0))

        # Password field
        tk.Label(form_frame, text="Password:", bg="#f2f2f2",
                 font=("Arial", 10), anchor="w").grid(row=1, column=0, sticky="w", pady=6)
        self.password_entry = tk.Entry(form_frame, width=28, font=("Arial", 10), show="*")
        self.password_entry.grid(row=1, column=1, pady=6, padx=(8, 0))

        # Pressing Enter in the password field triggers login
        self.password_entry.bind("<Return>", lambda event: self._handle_login())

        # Login button
        login_button = tk.Button(
            self.root, text="Login", width=20, bg="#2e7d32", fg="white",
            font=("Arial", 10, "bold"), command=self._handle_login
        )
        login_button.pack(pady=(20, 5))

        # Forgot password link-style button
        forgot_button = tk.Button(
            self.root, text="Forgot Password?", bg="#f2f2f2", fg="#1565c0",
            font=("Arial", 9, "underline"), relief="flat", cursor="hand2",
            command=self._open_forgot_password_dialog
        )
        forgot_button.pack(pady=(0, 10))

        hint_label = tk.Label(
            self.root, text="Default: admin / admin123",
            font=("Arial", 8), bg="#f2f2f2", fg="#888888"
        )
        hint_label.pack(side="bottom", pady=10)

    # -----------------------------------------------------------
    # EVENT HANDLERS
    # -----------------------------------------------------------
    def _handle_login(self):
        """Reads the form fields, calls auth.attempt_login(), and reacts."""
        username = self.username_entry.get()
        password = self.password_entry.get()

        success, message = auth.attempt_login(username, password)

        if success:
            self.on_login_success(username.strip())
        else:
            messagebox.showerror("Login Failed", message)
            self.password_entry.delete(0, tk.END)

    def _open_forgot_password_dialog(self):
        """Opens a small popup window for the forgot-password flow."""
        ForgotPasswordDialog(self.root)


class ForgotPasswordDialog:
    """
    A simple popup window that lets a user reset their password by
    answering a security question. Kept as a separate small class so
    LoginWindow stays focused on the main login form.
    """

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Reset Password")
        self.window.geometry("340x260")
        self.window.resizable(False, False)
        self.window.configure(bg="#f2f2f2")
        self.window.grab_set()  # makes this a modal dialog

        tk.Label(self.window, text="Reset Your Password", font=("Arial", 11, "bold"),
                 bg="#f2f2f2").pack(pady=(15, 10))

        form_frame = tk.Frame(self.window, bg="#f2f2f2")
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="Username:", bg="#f2f2f2").grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = tk.Entry(form_frame, width=22)
        self.username_entry.grid(row=0, column=1, pady=5)

        tk.Label(form_frame, text="Security Answer:", bg="#f2f2f2").grid(row=1, column=0, sticky="w", pady=5)
        self.answer_entry = tk.Entry(form_frame, width=22)
        self.answer_entry.grid(row=1, column=1, pady=5)

        tk.Label(form_frame, text="New Password:", bg="#f2f2f2").grid(row=2, column=0, sticky="w", pady=5)
        self.new_password_entry = tk.Entry(form_frame, width=22, show="*")
        self.new_password_entry.grid(row=2, column=1, pady=5)

        hint_label = tk.Label(
            self.window, text="Hint: security answer for 'admin' is the\nname of Sierra Leone's capital city.",
            font=("Arial", 8), bg="#f2f2f2", fg="#888888", justify="center"
        )
        hint_label.pack(pady=(5, 5))

        tk.Button(self.window, text="Reset Password", bg="#1565c0", fg="white",
                  command=self._handle_reset).pack(pady=10)

    def _handle_reset(self):
        username = self.username_entry.get()
        answer = self.answer_entry.get()
        new_password = self.new_password_entry.get()

        success, message = auth.reset_password(username, answer, new_password)

        if success:
            messagebox.showinfo("Success", message)
            self.window.destroy()
        else:
            messagebox.showerror("Reset Failed", message)
