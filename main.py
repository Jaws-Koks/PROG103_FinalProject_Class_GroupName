"""
main.py
-------
Entry point for the Household Waste Collection Tracker.

Run this file to start the application:
    python main.py

Flow:
  1. Ensure the database and tables exist.
  2. Show the Login window.
  3. On successful login, close the login window and open the
     Dashboard window in the same root, in a new Tk window.
  4. On logout, close the dashboard and show the login window again.
"""

import tkinter as tk

import database
from gui.login_window import LoginWindow
from gui.dashboard_window import DashboardWindow


class WasteTrackerApp:
    """
    Top-level controller that switches between the Login window and
    the Dashboard window inside a single Tk root, so we are not
    juggling multiple independent mainloops.
    """

    def __init__(self):
        database.initialize_database()
        self.root = tk.Tk()
        self._show_login()

    def _show_login(self):
        self._clear_root()
        self.root.geometry("380x320")
        LoginWindow(self.root, on_login_success=self._show_dashboard)

    def _show_dashboard(self, username):
        self._clear_root()
        self.root.geometry("1100x700")
        DashboardWindow(self.root, username, on_logout=self._show_login)

    def _clear_root(self):
        """Removes all widgets currently in the root window."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = WasteTrackerApp()
    app.run()
