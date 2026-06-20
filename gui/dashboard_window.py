"""
gui/dashboard_window.py
------------------------
The main dashboard window for the Household Waste Collection
Tracker. Shown after a successful login.

Responsibilities of THIS file: build tkinter widgets, read what
the user typed/selected, and call functions in database.py,
logic.py, charts.py, and reports.py to do the actual work. This
file does not calculate statistics, validate data, or query SQL
directly -- it delegates, which keeps GUI and logic separated.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database
import logic
import charts
import reports

TABLE_COLUMNS = ("id", "full_name", "gender", "zone", "waste_type",
                  "weight_kg", "status", "created_date", "last_collection_date")
COLUMN_LABELS = ("ID", "Name", "Gender", "Zone", "Waste Type",
                  "Weight (kg)", "Status", "Created", "Last Collection")


class DashboardWindow:
    def __init__(self, root, username, on_logout):
        self.root = root
        self.username = username
        self.on_logout = on_logout

        self.root.title("Waste Tracker - Dashboard")
        self.root.geometry("1100x700")
        self.root.minsize(950, 600)

        self.all_records = []   # cached list of dicts, refreshed from DB
        self.chart_canvas = None  # currently embedded chart, so we can remove it

        self._build_layout()
        self.refresh_records()

    # -----------------------------------------------------------
    # LAYOUT CONSTRUCTION
    # -----------------------------------------------------------
    def _build_layout(self):
        self._build_top_bar()

        # Notebook (tabs) keeps Records and Analytics visually separate
        # without needing multiple windows.
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        self.records_tab = tk.Frame(self.notebook)
        self.analytics_tab = tk.Frame(self.notebook)
        self.reports_tab = tk.Frame(self.notebook)

        self.notebook.add(self.records_tab, text="Records")
        self.notebook.add(self.analytics_tab, text="Analytics")
        self.notebook.add(self.reports_tab, text="Reports")

        self._build_records_tab()
        self._build_analytics_tab()
        self._build_reports_tab()

        # Rebuild charts only when the Analytics tab is actually opened,
        # so we are not redrawing matplotlib figures the user never sees.
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    def _build_top_bar(self):
        top_bar = tk.Frame(self.root, bg="#2e7d32", height=50)
        top_bar.pack(fill="x")

        tk.Label(top_bar, text="Household Waste Collection Tracker",
                 bg="#2e7d32", fg="white", font=("Arial", 13, "bold")).pack(side="left", padx=15, pady=10)

        tk.Label(top_bar, text=f"Logged in as: {self.username}",
                 bg="#2e7d32", fg="white", font=("Arial", 9)).pack(side="right", padx=10)

        tk.Button(top_bar, text="Logout", command=self._handle_logout,
                  bg="white", fg="#2e7d32").pack(side="right", padx=10)

    # -----------------------------------------------------------
    # RECORDS TAB
    # -----------------------------------------------------------
    def _build_records_tab(self):
        # --- Add new record form ---
        form_frame = tk.LabelFrame(self.records_tab, text="Add New Record", padx=10, pady=10)
        form_frame.pack(fill="x", padx=10, pady=(10, 5))

        self.name_entry = self._labeled_entry(form_frame, "Full Name", 0, 0)
        self.gender_combo = self._labeled_combo(form_frame, "Gender",
                                                 ["Male", "Female", "Other"], 0, 2)
        self.zone_entry = self._labeled_entry(form_frame, "Zone", 0, 4)

        self.contact_entry = self._labeled_entry(form_frame, "Contact", 1, 0)
        self.waste_type_combo = self._labeled_combo(form_frame, "Waste Type",
                                                      ["Organic", "Plastic", "Metal", "Mixed", "Paper"], 1, 2)
        self.weight_entry = self._labeled_entry(form_frame, "Weight (kg)", 1, 4)

        self.status_combo = self._labeled_combo(form_frame, "Status",
                                                  ["Active", "Inactive", "Pending"], 2, 0)

        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=2, column=2, columnspan=4, pady=(10, 0), sticky="w")
        tk.Button(button_frame, text="Add Record", bg="#2e7d32", fg="white",
                  command=self._handle_add_record).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clear Form", command=self._clear_form).pack(side="left", padx=5)

        # --- Search and filter bar ---
        filter_frame = tk.Frame(self.records_tab)
        filter_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(filter_frame, text="Search:").pack(side="left", padx=(0, 5))
        self.search_entry = tk.Entry(filter_frame, width=20)
        self.search_entry.pack(side="left", padx=(0, 15))
        self.search_entry.bind("<KeyRelease>", lambda event: self._apply_filters())

        tk.Label(filter_frame, text="Gender:").pack(side="left", padx=(0, 5))
        self.gender_filter = ttk.Combobox(filter_frame, width=10, state="readonly",
                                           values=["All", "Male", "Female", "Other"])
        self.gender_filter.set("All")
        self.gender_filter.pack(side="left", padx=(0, 15))
        self.gender_filter.bind("<<ComboboxSelected>>", lambda event: self._apply_filters())

        tk.Label(filter_frame, text="Status:").pack(side="left", padx=(0, 5))
        self.status_filter = ttk.Combobox(filter_frame, width=10, state="readonly",
                                           values=["All", "Active", "Inactive", "Pending"])
        self.status_filter.set("All")
        self.status_filter.pack(side="left", padx=(0, 15))
        self.status_filter.bind("<<ComboboxSelected>>", lambda event: self._apply_filters())

        tk.Label(filter_frame, text="Period:").pack(side="left", padx=(0, 5))
        self.period_filter = ttk.Combobox(filter_frame, width=10, state="readonly",
                                           values=["All", "Daily", "Weekly", "Monthly", "Yearly"])
        self.period_filter.set("All")
        self.period_filter.pack(side="left", padx=(0, 15))
        self.period_filter.bind("<<ComboboxSelected>>", lambda event: self._apply_filters())

        tk.Button(filter_frame, text="Reset Filters", command=self._reset_filters).pack(side="left")

        # --- Records table ---
        table_frame = tk.Frame(self.records_tab)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        self.tree = ttk.Treeview(table_frame, columns=TABLE_COLUMNS, show="headings")
        for column_id, label in zip(TABLE_COLUMNS, COLUMN_LABELS):
            self.tree.heading(column_id, text=label)
            self.tree.column(column_id, width=100, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status_bar_label = tk.Label(self.records_tab, text="", anchor="w", fg="#555555")
        self.status_bar_label.pack(fill="x", padx=12, pady=(0, 5))

    def _labeled_entry(self, parent, label_text, row, column):
        tk.Label(parent, text=label_text).grid(row=row, column=column, sticky="w", padx=5, pady=4)
        entry = tk.Entry(parent, width=18)
        entry.grid(row=row, column=column + 1, padx=5, pady=4)
        return entry

    def _labeled_combo(self, parent, label_text, options, row, column):
        tk.Label(parent, text=label_text).grid(row=row, column=column, sticky="w", padx=5, pady=4)
        combo = ttk.Combobox(parent, width=15, state="readonly", values=options)
        combo.grid(row=row, column=column + 1, padx=5, pady=4)
        return combo

    # -----------------------------------------------------------
    # ANALYTICS TAB
    # -----------------------------------------------------------
    def _build_analytics_tab(self):
        controls_frame = tk.Frame(self.analytics_tab)
        controls_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(controls_frame, text="Chart Type:").pack(side="left", padx=(0, 5))
        self.chart_type_combo = ttk.Combobox(
            controls_frame, width=28, state="readonly",
            values=[
                "Bar Chart - Records by Status",
                "Bar Chart - Records by Gender",
                "Pie Chart - Gender Distribution",
                "Pie Chart - Status Distribution",
                "Line Graph - Monthly Trend",
            ]
        )
        self.chart_type_combo.current(0)
        self.chart_type_combo.pack(side="left", padx=(0, 15))

        tk.Button(controls_frame, text="Generate Chart", bg="#1565c0", fg="white",
                  command=self._render_selected_chart).pack(side="left")

        self.chart_container = tk.Frame(self.analytics_tab)
        self.chart_container.pack(fill="both", expand=True, padx=10, pady=10)

    def _on_tab_changed(self, event):
        """Auto-renders a chart the first time the Analytics tab is opened."""
        selected_tab_text = self.notebook.tab(self.notebook.select(), "text")
        if selected_tab_text == "Analytics" and self.chart_canvas is None:
            self._render_selected_chart()

    def _render_selected_chart(self):
        """Builds the chosen chart from charts.py and embeds it in the tab."""
        # Remove any previously embedded chart first
        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()
            self.chart_canvas = None

        chart_choice = self.chart_type_combo.get()
        records = self.all_records

        if not records:
            tk.Label(self.chart_container, text="No data available to chart.").pack()
            return

        if chart_choice == "Bar Chart - Records by Status":
            figure = charts.build_status_bar_chart(records)
        elif chart_choice == "Bar Chart - Records by Gender":
            figure = charts.build_gender_bar_chart(records)
        elif chart_choice == "Pie Chart - Gender Distribution":
            figure = charts.build_pie_chart(records, "gender", "Gender Distribution")
        elif chart_choice == "Pie Chart - Status Distribution":
            figure = charts.build_pie_chart(records, "status", "Status Distribution")
        else:
            figure = charts.build_trend_line_graph(records)

        self.chart_canvas = FigureCanvasTkAgg(figure, master=self.chart_container)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)

    # -----------------------------------------------------------
    # REPORTS TAB
    # -----------------------------------------------------------
    def _build_reports_tab(self):
        frame = tk.Frame(self.reports_tab)
        frame.pack(padx=20, pady=20, anchor="nw")

        tk.Label(frame, text="Generate a PDF Report", font=("Arial", 12, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))

        tk.Label(frame, text="Report Type:").grid(row=1, column=0, sticky="w", pady=5)
        self.report_type_combo = ttk.Combobox(frame, width=15, state="readonly",
                                               values=["Weekly", "Monthly", "Yearly"])
        self.report_type_combo.current(0)
        self.report_type_combo.grid(row=1, column=1, sticky="w", pady=5, padx=10)

        tk.Button(frame, text="Generate PDF", bg="#2e7d32", fg="white",
                  command=self._handle_generate_report).grid(row=2, column=0, columnspan=2, pady=15, sticky="w")

        self.report_status_label = tk.Label(frame, text="", fg="#1565c0", wraplength=400, justify="left")
        self.report_status_label.grid(row=3, column=0, columnspan=2, sticky="w")

    def _handle_generate_report(self):
        report_type = self.report_type_combo.get()
        start_date, end_date = logic.get_date_range_for_report(report_type)
        matching_records = logic.records_in_date_range(self.all_records, start_date, end_date)

        output_path = reports.generate_pdf_report(report_type, matching_records)
        self.report_status_label.config(
            text=f"{report_type} report generated with {len(matching_records)} record(s).\nSaved to: {output_path}"
        )

    # -----------------------------------------------------------
    # DATA REFRESH / FILTER / SEARCH
    # -----------------------------------------------------------
    def refresh_records(self):
        """Re-fetches all records from the database and redraws the table."""
        rows = database.fetch_all_records()
        self.all_records = logic.rows_to_dicts(rows)
        self._apply_filters()

    def _apply_filters(self):
        """Applies the current search term and dropdown filters, then redraws the table."""
        records = self.all_records

        search_term = self.search_entry.get()
        records = logic.search_records(records, search_term)

        gender = self.gender_filter.get()
        status = self.status_filter.get()
        period = self.period_filter.get()
        records = logic.filter_records(records, gender=gender, status=status, period=period)

        self._populate_table(records)

    def _reset_filters(self):
        self.search_entry.delete(0, tk.END)
        self.gender_filter.set("All")
        self.status_filter.set("All")
        self.period_filter.set("All")
        self._apply_filters()

    def _populate_table(self, records):
        self.tree.delete(*self.tree.get_children())
        for record in records:
            values = tuple(record[column] for column in TABLE_COLUMNS)
            self.tree.insert("", "end", values=values)

        total_weight = logic.total_weight_collected(records)
        overdue_count = sum(1 for record in records if logic.is_overdue(record))
        self.status_bar_label.config(
            text=f"Showing {len(records)} record(s)  |  "
                 f"Total weight: {total_weight} kg  |  "
                 f"Overdue collections: {overdue_count}"
        )

    # -----------------------------------------------------------
    # ADD RECORD
    # -----------------------------------------------------------
    def _handle_add_record(self):
        full_name = self.name_entry.get()
        gender = self.gender_combo.get()
        zone = self.zone_entry.get()
        contact = self.contact_entry.get()
        waste_type = self.waste_type_combo.get()
        weight_text = self.weight_entry.get()
        status = self.status_combo.get()

        is_valid, error_message = logic.validate_new_record(
            full_name, gender, zone, contact, waste_type, weight_text, status
        )

        if not is_valid:
            messagebox.showwarning("Invalid Input", error_message)
            return

        from datetime import datetime
        today_string = datetime.now().strftime("%Y-%m-%d")

        record = (
            full_name.strip(), gender, zone.strip(), contact.strip(),
            waste_type, float(weight_text), status, today_string, today_string
        )
        database.insert_record(record)

        messagebox.showinfo("Success", "Record added successfully.")
        self._clear_form()
        self.refresh_records()

    def _clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.zone_entry.delete(0, tk.END)
        self.contact_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.gender_combo.set("")
        self.waste_type_combo.set("")
        self.status_combo.set("")

    # -----------------------------------------------------------
    # LOGOUT
    # -----------------------------------------------------------
    def _handle_logout(self):
        answer = messagebox.askyesno("Logout", "Are you sure you want to log out?")
        if answer:
            self.on_logout()
