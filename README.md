# Household Waste Collection Tracker

A GUI-based Python desktop application that helps community waste officers
in Sierra Leone register households, log waste collections, monitor
collection status, and generate reports — replacing manual paper logbooks
with a structured digital system.

Built for **PROG103: Principles of Structured Programming**, Limkokwing
University of Creative Technology, Sierra Leone.

## Problem Statement

Many communities in Freetown and across Sierra Leone (e.g. Kroo Bay,
Wellington, Calaba Town) struggle with inconsistent waste collection
record-keeping. Paper-based logs make it difficult to know which
households have been served, how much waste is being collected, or where
collection is falling behind — contributing to blocked drains, flooding,
and disease outbreaks during the rainy season.

This system gives waste officers a simple digital tool to register
households, log collections, track overdue pickups, visualize trends, and
generate shareable PDF reports.

## Sustainable Development Goal Alignment

- **SDG 11 — Sustainable Cities and Communities**: supports better
  municipal waste management and service delivery tracking.
- **SDG 3 — Good Health and Well-being**: reduces health risks linked to
  uncollected waste (cholera, malaria-breeding stagnant water, etc.).

## Features

- **Secure login** with username/password (hashed, stored in SQLite) and
  a "Forgot Password" flow using a security question.
- **Records dashboard** with 25 preloaded sample records of realistic
  Sierra Leonean households.
- **Add new records** through a validated input form.
- **Search** records by name, ID, status, or zone.
- **Filter** records by gender, status, and time period (daily / weekly /
  monthly / yearly).
- **Data visualization**: bar charts, pie charts, and a line graph showing
  registration trends, gender split, and status breakdown.
- **PDF report generation** for Weekly, Monthly, and Yearly periods,
  including summary statistics and a full records table.
- **SQLite database** for fast, structured, file-based storage with no
  separate server required.

## Project Structure

```
waste-tracker/
├── main.py                  # Application entry point
├── auth.py                  # Login / password reset logic
├── database.py               # SQLite schema and queries
├── logic.py                  # Search, filter, validation, statistics
├── charts.py                  # Matplotlib chart builders
├── reports.py                 # PDF report generation
├── seed_data.py               # Creates sample data + default admin user
├── gui/
│   ├── login_window.py        # Login screen
│   └── dashboard_window.py    # Main dashboard (records, analytics, reports)
├── data/
│   └── waste_tracker.db       # SQLite database (created on first run)
├── requirements.txt
├── LICENSE                     # MIT License
└── README.md
```

This structure separates the **GUI layer** (`gui/`) from the **business
logic** (`logic.py`, `auth.py`) and the **data layer** (`database.py`),
satisfying the structured programming requirement to keep interface code
and program logic independent.

## Structured Programming Concepts Demonstrated

| Concept | Where |
|---|---|
| Variables & constants | `OVERDUE_DAYS_THRESHOLD`, `VALID_GENDERS` in `logic.py` |
| Data types | strings, floats, dates, lists, dictionaries throughout |
| Decision structures (`if/elif/else`) | `validate_new_record()`, `_within_period()` |
| Iteration (loops) | `search_records()`, `count_by_field()`, `monthly_registration_trend()` |
| User-defined functions | 25+ functions across modules (far exceeding the minimum of 3) |
| Input validation | `validate_new_record()` |
| Modular design | separate modules per responsibility (auth, database, logic, charts, reports, GUI) |

## Requirements

- Python 3.10+
- `tkinter` (included with most standard Python installations)
- See `requirements.txt` for additional packages

## Installation

```bash
git clone <your-repository-url>
cd waste-tracker
pip install -r requirements.txt
```

## First-Time Setup

Run the seed script once to create the database, a default admin account,
and 25 sample records:

```bash
python seed_data.py
```

Default login credentials:
- **Username:** `admin`
- **Password:** `admin123`
- **Security question answer (for password reset):** the name of Sierra
  Leone's capital city

## Running the Application

```bash
python main.py
```

## Data Accessibility & Interoperability

- All data is stored in a standard **SQLite** database file
  (`data/waste_tracker.db`), which can be opened and inspected using any
  SQLite-compatible tool (e.g. DB Browser for SQLite) independently of
  this application.
- Reports are exported as standard **PDF** files, viewable on any device
  without needing this application installed.

## Privacy & Ethical Data Use

- Passwords are never stored in plain text — they are hashed using
  SHA-256 before being saved to the database.
- Household contact information is only used for collection
  coordination and is not shared with any third party.
- Only authenticated users (waste officers/administrators) can view or
  modify household records.

## License

This project is licensed under the [MIT License](LICENSE) — free to use,
modify, and distribute with attribution.

## Author

PROG103 Final Project — Principles of Structured Programming
Limkokwing University of Creative Technology, Sierra Leone
