"""
logic.py
--------
All business logic for the Household Waste Collection Tracker.

This module contains the program's "thinking" -- searching,
filtering, validating, and summarising data. It NEVER touches
tkinter and it NEVER touches sqlite3 directly; it works on plain
Python data (lists of dicts) that the GUI layer fetches from
database.py and passes in.

Keeping logic separate from both the GUI and the database is what
the brief calls "Separate GUI and logic" under Advanced & Quality
Requirements.
"""

from datetime import datetime, timedelta

# ---------------------------------------------------------------
# CONSTANTS
# ---------------------------------------------------------------
OVERDUE_DAYS_THRESHOLD = 14          # days since last collection -> overdue
VALID_GENDERS = ("Male", "Female", "Other")
VALID_STATUSES = ("Active", "Inactive", "Pending")
DATE_FORMAT = "%Y-%m-%d"


# ---------------------------------------------------------------
# CONVERSION HELPERS
# ---------------------------------------------------------------
def row_to_dict(row):
    """
    Converts a sqlite3.Row object into a plain dictionary so the
    rest of this module (and the GUI) never needs to import sqlite3.
    """
    return dict(row)


def rows_to_dicts(rows):
    """Converts a list of sqlite3.Row objects into a list of dicts."""
    return [row_to_dict(row) for row in rows]


# ---------------------------------------------------------------
# VALIDATION FUNCTIONS
# ---------------------------------------------------------------
def validate_new_record(full_name, gender, zone, contact, waste_type,
                         weight_text, status):
    """
    Validates user input before it is saved as a new record.
    Returns a tuple: (is_valid: bool, error_message: str)

    This is one of the required user-defined functions and is the
    main place 'if/elif/else' decision logic is demonstrated for
    input handling.
    """
    if not full_name.strip():
        return False, "Full name cannot be empty."
    elif gender not in VALID_GENDERS:
        return False, "Please select a valid gender."
    elif not zone.strip():
        return False, "Zone/address cannot be empty."
    elif not contact.strip():
        return False, "Contact information cannot be empty."
    elif not waste_type.strip():
        return False, "Please select a waste type."
    elif status not in VALID_STATUSES:
        return False, "Please select a valid status."

    try:
        weight_value = float(weight_text)
    except ValueError:
        return False, "Weight must be a number (e.g. 12.5)."

    if weight_value <= 0:
        return False, "Weight must be greater than zero."

    return True, ""


# ---------------------------------------------------------------
# STATUS / OVERDUE LOGIC
# ---------------------------------------------------------------
def days_since(date_string):
    """
    Returns the number of days between today and the given date
    string (format YYYY-MM-DD). Returns None if the date is invalid
    or missing.
    """
    if not date_string:
        return None
    try:
        past_date = datetime.strptime(date_string, DATE_FORMAT)
    except ValueError:
        return None
    return (datetime.now() - past_date).days


def is_overdue(record):
    """
    Returns True if a record's last collection date is older than
    OVERDUE_DAYS_THRESHOLD days. Used to flag households that need
    a follow-up pickup.
    """
    days = days_since(record.get("last_collection_date"))
    if days is None:
        return False
    return days > OVERDUE_DAYS_THRESHOLD


# ---------------------------------------------------------------
# SEARCH
# ---------------------------------------------------------------
def search_records(records, search_term):
    """
    Returns the subset of `records` where the search term appears
    in the name, the record ID, or the status (case-insensitive).
    An empty search term returns all records unchanged.
    """
    if not search_term.strip():
        return records

    term = search_term.strip().lower()
    matching_records = []

    for record in records:
        name_match = term in record["full_name"].lower()
        id_match = term == str(record["id"])
        status_match = term in record["status"].lower()
        zone_match = term in record["zone"].lower()

        if name_match or id_match or status_match or zone_match:
            matching_records.append(record)

    return matching_records


# ---------------------------------------------------------------
# FILTER
# ---------------------------------------------------------------
def filter_records(records, gender=None, status=None, period=None):
    """
    Returns the subset of `records` matching ALL of the given
    filters. Any filter left as None (or "All") is ignored.

    gender: "Male" | "Female" | "Other" | None
    status: "Active" | "Inactive" | "Pending" | None
    period: "Daily" | "Weekly" | "Monthly" | "Yearly" | None
            (filters by created_date relative to today)
    """
    filtered = records

    if gender and gender != "All":
        filtered = [r for r in filtered if r["gender"] == gender]

    if status and status != "All":
        filtered = [r for r in filtered if r["status"] == status]

    if period and period != "All":
        filtered = [r for r in filtered if _within_period(r["created_date"], period)]

    return filtered


def _within_period(date_string, period):
    """
    Helper for filter_records(). Returns True if `date_string` falls
    within the given relative period counting back from today.
    """
    days = days_since(date_string)
    if days is None:
        return False

    if period == "Daily":
        return days <= 1
    elif period == "Weekly":
        return days <= 7
    elif period == "Monthly":
        return days <= 30
    elif period == "Yearly":
        return days <= 365
    else:
        return True


# ---------------------------------------------------------------
# SUMMARY STATISTICS (used by charts + PDF reports)
# ---------------------------------------------------------------
def count_by_field(records, field_name):
    """
    Generic counter: returns a dict mapping each distinct value of
    `field_name` to how many records have that value.
    Example: count_by_field(records, "status")
             -> {"Active": 10, "Inactive": 8, "Pending": 7}
    """
    counts = {}
    for record in records:
        value = record.get(field_name, "Unknown")
        if value in counts:
            counts[value] += 1
        else:
            counts[value] = 1
    return counts


def total_weight_collected(records):
    """Returns the sum of weight_kg across all given records."""
    total = 0.0
    for record in records:
        total += record["weight_kg"]
    return round(total, 1)


def monthly_registration_trend(records):
    """
    Returns a dict mapping "YYYY-MM" -> number of records created
    in that month. Used for the line graph of registrations over
    time. Returned in chronological order.
    """
    monthly_counts = {}
    for record in records:
        created_date = record.get("created_date", "")
        if len(created_date) >= 7:
            month_key = created_date[:7]  # "YYYY-MM"
            monthly_counts[month_key] = monthly_counts.get(month_key, 0) + 1

    sorted_keys = sorted(monthly_counts.keys())
    return {key: monthly_counts[key] for key in sorted_keys}


def get_date_range_for_report(report_type, reference_date=None):
    """
    Given a report_type of "Weekly", "Monthly", or "Yearly",
    returns (start_date, end_date) as datetime objects covering
    that period, ending at reference_date (defaults to today).

    This centralises the date-range math so reports.py and the GUI
    don't duplicate it.
    """
    if reference_date is None:
        reference_date = datetime.now()

    if report_type == "Weekly":
        start_date = reference_date - timedelta(days=7)
    elif report_type == "Monthly":
        start_date = reference_date - timedelta(days=30)
    elif report_type == "Yearly":
        start_date = reference_date - timedelta(days=365)
    else:
        raise ValueError(f"Unknown report_type: {report_type}")

    return start_date, reference_date


def records_in_date_range(records, start_date, end_date):
    """
    Returns only the records whose created_date falls between
    start_date and end_date (inclusive), given as datetime objects.
    """
    filtered = []
    for record in records:
        try:
            created = datetime.strptime(record["created_date"], DATE_FORMAT)
        except (ValueError, KeyError):
            continue
        if start_date <= created <= end_date:
            filtered.append(record)
    return filtered
