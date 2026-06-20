"""
charts.py
---------
Builds matplotlib figures for the dashboard's data visualisation
panel: a bar chart, a pie chart, and a line graph.

Each function returns a matplotlib Figure object. The GUI layer
(dashboard_window.py) is responsible for embedding that Figure into
a tkinter widget using FigureCanvasTkAgg. This module never imports
tkinter, keeping chart-building logic independent of the GUI.
"""

import matplotlib
matplotlib.use("TkAgg")  # required so charts render inside the tkinter window
import matplotlib.pyplot as plt

import logic


def build_status_bar_chart(records):
    """
    Returns a bar chart Figure comparing the number of records in
    each status category (Active / Inactive / Pending).
    """
    counts = logic.count_by_field(records, "status")
    labels = list(counts.keys())
    values = list(counts.values())

    figure, axis = plt.subplots(figsize=(4.5, 3.2))
    axis.bar(labels, values, color=["#2e7d32", "#c62828", "#f9a825"])
    axis.set_title("Records by Status")
    axis.set_ylabel("Number of Records")
    figure.tight_layout()
    return figure


def build_gender_bar_chart(records):
    """
    Returns a bar chart Figure comparing the number of records by
    gender (Male / Female / Other).
    """
    counts = logic.count_by_field(records, "gender")
    labels = list(counts.keys())
    values = list(counts.values())

    figure, axis = plt.subplots(figsize=(4.5, 3.2))
    axis.bar(labels, values, color=["#1565c0", "#ad1457", "#6a1b9a"])
    axis.set_title("Records by Gender")
    axis.set_ylabel("Number of Records")
    figure.tight_layout()
    return figure


def build_pie_chart(records, field_name, title):
    """
    Returns a generic pie chart Figure showing the percentage
    distribution of the given field (e.g. "gender" or "status").
    """
    counts = logic.count_by_field(records, field_name)
    labels = list(counts.keys())
    values = list(counts.values())

    figure, axis = plt.subplots(figsize=(4.5, 3.5))
    axis.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    axis.set_title(title)
    figure.tight_layout()
    return figure


def build_trend_line_graph(records):
    """
    Returns a line graph Figure showing the number of new
    registrations per month, demonstrating trends over time.
    """
    monthly_counts = logic.monthly_registration_trend(records)
    months = list(monthly_counts.keys())
    values = list(monthly_counts.values())

    figure, axis = plt.subplots(figsize=(6.5, 3.2))
    axis.plot(months, values, marker="o", color="#00695c")
    axis.set_title("Monthly Registration Trend")
    axis.set_ylabel("New Records")
    axis.tick_params(axis="x", rotation=45)
    figure.tight_layout()
    return figure
