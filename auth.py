"""
auth.py
-------
Authentication logic for the Household Waste Collection Tracker.

Handles checking login credentials and resetting a forgotten
password via a security question. This module talks to
database.py for storage but contains no tkinter code, so it can
be tested and reused independently of the GUI.
"""

import database


def attempt_login(username, password):
    """
    Checks the given username/password against the database.
    Returns a tuple: (success: bool, message: str)
    """
    if not username.strip() or not password.strip():
        return False, "Username and password are required."

    user = database.get_user_by_username(username.strip())
    if user is None:
        return False, "Incorrect username or password."

    expected_hash = database.hash_text(password)
    if user["password_hash"] != expected_hash:
        return False, "Incorrect username or password."

    return True, "Login successful."


def reset_password(username, security_answer, new_password):
    """
    Resets a user's password if the supplied security answer
    matches the one on record. This is the "Forgot Password" flow.
    Returns a tuple: (success: bool, message: str)
    """
    if not username.strip() or not security_answer.strip() or not new_password.strip():
        return False, "All fields are required."

    user = database.get_user_by_username(username.strip())
    if user is None:
        return False, "No account found with that username."

    expected_hash = database.hash_text(security_answer.lower().strip())
    if user["security_answer_hash"] != expected_hash:
        return False, "Security answer is incorrect."

    if len(new_password) < 4:
        return False, "New password must be at least 4 characters."

    database.update_user_password(username.strip(), new_password)
    return True, "Password reset successful. You can now log in."
