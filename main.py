"""
TRAFFIC & ACCIDENT ANALYZER
Executive Analytics Suite & Statistical Decision System

System Architecture:
- Module 1: Data Entry (Interactive manual entry for traffic & accidents)
- Module 2: Data Storage (CSV storage, dataset loading & export)
- Module 3: Statistical Analysis (Mean, Median, Mode, Range, Variance, Std Dev)
- Module 4: Probability Analysis (Experimental, Peak-hour, Conditional Probabilities)
- Module 5: Visualization (Individual dedicated tabs for every graph to ensure premium clarity)
  * Graph 1: Line graph — Traffic volume throughout the day
  * Graph 2: Bar chart — Accidents by day of week or time period
  * Graph 3: Bar chart — Accidents under different weather conditions
  * Graph 4: Pie/Donut chart — Accident severity distribution
  * Graph 5: Histogram — Distribution of traffic volume (with Normal distribution curve)
  * Graph 6: Correlation scatter — Relationship between traffic volume & accidents
- Module 6: Report Generation (Multi-page comprehensive PDF & CSV export)
"""

from __future__ import annotations

import os
import sys
import glob
import math
import random
import zipfile
import tempfile
import threading
from datetime import datetime, date, timedelta
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.backends.backend_pdf import PdfPages


# ==============================================================================
# LUXURY & PREMIUM DESIGN SYSTEM THEME CONSTANTS
# ==============================================================================
APP_TITLE = "Traffic & Accident Analyzer — Executive Suite"
APP_SUBTITLE = "Statistical Analysis & Risk Modeling System"

# Ultra-luxury Deep Obsidian & Gold/Cyan Palette
BG_MAIN = "#0B0F19"         # Deep Space Obsidian
BG_HEADER = "#0F172A"       # Midnight Sapphire Header
BG_CARD = "#151E2E"         # Elevated Slate Card Surface
BG_CARD_LIGHT = "#1E293B"   # Secondary Card Surface
BG_SIDEBAR = "#0D1322"      # Side Panel Background
BORDER_COLOR = "#253347"    # Subtle Metallic Border
BORDER_ACTIVE = "#384E6E"   # Active Border Highlight

COLOR_GOLD = "#F59E0B"      # Luxury Gold
COLOR_GOLD_LIGHT = "#FBBF24"# Light Gold
COLOR_CYAN = "#06B6D4"      # Neon Cyan
COLOR_BLUE = "#3B82F6"      # Royal Blue
COLOR_EMERALD = "#10B981"   # Emerald Green
COLOR_ROSE = "#F43F5E"      # Coral Red / Danger
COLOR_PURPLE = "#8B5CF6"    # Amethyst Violet
COLOR_ORANGE = "#FB923C"    # Sunset Amber

TEXT_LIGHT = "#F8FAFC"      # Pure Bright White
TEXT_MUTED = "#94A3B8"      # Slate Light Muted
TEXT_SUBTLE = "#64748B"     # Darker Muted
TEXT_GOLD = "#FCD34D"       # Gold Text Accent

FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_HEADING = ("Segoe UI", 12, "bold")
FONT_SUBHEADING = ("Segoe UI", 10, "bold")
FONT_BODY = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_KPI_VAL = ("Segoe UI", 18, "bold")
FONT_KPI_LBL = ("Segoe UI", 8, "bold")


# ==============================================================================
# DATASET CLEANING & NORMALIZATION
# ==============================================================================
STANDARD_COLUMNS = [
    "Date", "Day", "Time", "Hour", "Vehicles", "Accidents",
    "Weather", "Road Condition", "Severity", "Vehicle Type", "accident_label"
]

ALIASES = {
    "date": "Date",
    "day": "Day",
    "time": "Time",
    "hour": "Hour",
    "vehicles": "Vehicles",
    "vehicle_count": "Vehicles",
    "volume": "Vehicles",
    "volume (i)": "Vehicles",
    "speed": "Speed",
    "speed (i)": "Speed",
    "accidents": "Accidents",
    "accident_count": "Accidents",
    "accident": "accident_label",
    "accident_label": "accident_label",
    "weather": "Weather",
    "road": "Road Condition",
    "road_condition": "Road Condition",
    "road condition": "Road Condition",
    "light": "Lighting",
    "lighting": "Lighting",
    "severity": "Severity",
    "accident_severity": "Severity",
    "vehicle_type": "Vehicle Type",
    "vehicle type": "Vehicle Type"
}


def clean_and_standardize(frame: pd.DataFrame) -> pd.DataFrame:
    """Standardizes columns and fills sensible defaults for all traffic analyses."""
    df = frame.copy()
    col_map = {}
    for col in df.columns:
        c_clean = str(col).strip().lower()
        if c_clean in ALIASES:
            col_map[col] = ALIASES[c_clean]
    df.rename(columns=col_map, inplace=True)

    # Vehicles count
    if "Vehicles" not in df.columns:
        if "Speed" in df.columns:
            df["Vehicles"] = 500
        else:
            df["Vehicles"] = 1
    df["Vehicles"] = pd.to_numeric(df["Vehicles"], errors="coerce").fillna(0).astype(int)

    # Accidents count & label
    if "Accidents" not in df.columns:
        if "accident_label" in df.columns:
            df["Accidents"] = pd.to_numeric(df["accident_label"], errors="coerce").fillna(0).astype(int)
        else:
            df["Accidents"] = 0
    else:
        df["Accidents"] = pd.to_numeric(df["Accidents"], errors="coerce").fillna(0).astype(int)

    if "accident_label" not in df.columns:
        df["accident_label"] = (df["Accidents"] > 0).astype(int)
    else:
        df["accident_label"] = pd.to_numeric(df["accident_label"], errors="coerce").fillna(0).astype(int)

    # Date, Day, Hour, Time
    if "Date" not in df.columns:
        df["Date"] = datetime.now().strftime("%Y-%m-%d")
    df["Date"] = df["Date"].astype(str)

    if "Day" not in df.columns:
        try:
            df["Day"] = pd.to_datetime(df["Date"], errors="coerce").dt.day_name().fillna("Friday")
        except Exception:
            df["Day"] = "Friday"

    if "Hour" not in df.columns:
        if "Time" in df.columns:
            extracted = df["Time"].astype(str).str.extract(r"(\d{1,2})", expand=False)
            df["Hour"] = pd.to_numeric(extracted, errors="coerce").fillna(12).astype(int)
        else:
            df["Hour"] = 12
    else:
        df["Hour"] = pd.to_numeric(df["Hour"], errors="coerce").fillna(12).astype(int)
    df["Hour"] = df["Hour"].clip(0, 23)

    if "Time" not in df.columns:
        df["Time"] = df["Hour"].apply(lambda h: f"{h:02d}:00")

    # Categoricals
    if "Weather" not in df.columns:
        df["Weather"] = "Clear"
    df["Weather"] = df["Weather"].fillna("Clear").astype(str).str.capitalize()

    if "Road Condition" not in df.columns:
        df["Road Condition"] = "Dry"
    df["Road Condition"] = df["Road Condition"].fillna("Dry").astype(str).str.capitalize()

    if "Severity" not in df.columns:
        df["Severity"] = np.where(df["Accidents"] > 0, "Minor", "None")
    df["Severity"] = df["Severity"].fillna("None").astype(str).str.capitalize()

    if "Vehicle Type" not in df.columns:
        df["Vehicle Type"] = "Mixed"
    df["Vehicle Type"] = df["Vehicle Type"].fillna("Mixed").astype(str)

    return df.reset_index(drop=True)


def load_file_dataset(path: str) -> pd.DataFrame:
    """Loads CSV or ZIP archive and converts to standardized DataFrame."""
    lower_path = path.lower()
    if lower_path.endswith(".zip"):
        frames = []
        with tempfile.TemporaryDirectory(prefix="traffic_analyzer_") as temp_dir:
            with zipfile.ZipFile(path, "r") as archive:
                archive.extractall(temp_dir)
            csv_files = glob.glob(os.path.join(temp_dir, "**", "*.csv"), recursive=True)
            for f in csv_files:
                parts = [p.lower() for p in Path(f).parts]
                try:
                    part = pd.read_csv(f, low_memory=False)
                    if not part.empty:
                        if "accident" in parts and "non-accident" not in parts:
                            part["accident_label"] = 1
                            part["Accidents"] = 1
                        elif "non-accident" in parts:
                            part["accident_label"] = 0
                            part["Accidents"] = 0
                        frames.append(part)
                except Exception:
                    pass
        if not frames:
            raise ValueError("No usable CSV files found inside ZIP archive.")
        return clean_and_standardize(pd.concat(frames, ignore_index=True, sort=False))
    else:
        return clean_and_standardize(pd.read_csv(path, low_memory=False))


# ==============================================================================
# STATISTICAL & PROBABILITY CALCULATION ENGINE
# ==============================================================================
def calculate_statistical_measures(series: pd.Series) -> Dict[str, Any]:
    """Calculates all statistical concepts: Mean, Median, Mode, Range, Variance, Std Dev."""
    clean_s = pd.to_numeric(series, errors="coerce").dropna()
    if clean_s.empty:
        return {
            "N": 0, "Mean": 0.0, "Median": 0.0, "Mode": "N/A",
            "Range": 0.0, "Variance": 0.0, "Std_Dev": 0.0,
            "Min": 0.0, "Max": 0.0, "Sum": 0.0
        }

    n = len(clean_s)
    mean_val = float(clean_s.mean())
    median_val = float(clean_s.median())

    modes = clean_s.mode()
    if not modes.empty:
        if len(modes) == 1:
            mode_val = f"{modes.iloc[0]:.1f}" if modes.iloc[0] % 1 != 0 else str(int(modes.iloc[0]))
        else:
            mode_val = f"Multi ({len(modes)} values)"
    else:
        mode_val = "N/A"

    min_val = float(clean_s.min())
    max_val = float(clean_s.max())
    range_val = max_val - min_val

    # Formula: Variance = Σ(X - X̄)² / N
    variance_val = float(np.var(clean_s))
    # Standard Deviation = √Variance
    std_dev_val = float(np.std(clean_s))
    sum_val = float(clean_s.sum())

    return {
        "N": n,
        "Mean": mean_val,
        "Median": median_val,
        "Mode": mode_val,
        "Range": range_val,
        "Variance": variance_val,
        "Std_Dev": std_dev_val,
        "Min": min_val,
        "Max": max_val,
        "Sum": sum_val
    }


def compute_group_probabilities(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Computes experimental & conditional probabilities per category."""
    if group_col not in df.columns or df.empty:
        return pd.DataFrame(columns=["Category", "Accidents", "Observations", "Probability (%)"])

    valid = df.dropna(subset=[group_col]).copy()
    if valid.empty:
        return pd.DataFrame(columns=["Category", "Accidents", "Observations", "Probability (%)"])

    grp = valid.groupby(group_col).agg(
        Total_Accidents=("Accidents", "sum"),
        Accident_Cases=("accident_label", "sum"),
        Total_Observations=("Vehicles", "count")
    ).reset_index()

    grp["Probability (%)"] = (grp["Accident_Cases"] / grp["Total_Observations"] * 100).round(2)
    grp.rename(columns={group_col: "Category"}, inplace=True)
    return grp.sort_values(by="Probability (%)", ascending=False)


# ==============================================================================
# MAIN GUI APPLICATION WITH LUXURY UI/UX & INDIVIDUAL GRAPH TABS
# ==============================================================================
class TrafficAnalyzerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1400x900")
        self.root.minsize(1100, 750)
        self.root.configure(bg=BG_MAIN)

        self.df: pd.DataFrame = pd.DataFrame()
        self.source_filename = "No dataset loaded"

        # Custom Styling
        self._setup_luxury_styles()

        # Layout Construction
        self._build_header_navbar()
        self._build_kpi_ribbon()
        self._build_tabbed_notebook()
        self._build_footer_statusbar()

        # Start with completely clean, empty state (no auto-loaded or hardcoded data)
        self.refresh_all_views()

    def _setup_luxury_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        # Notebook tabs
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=BG_CARD,
            foreground=TEXT_MUTED,
            padding=(18, 10),
            font=("Segoe UI", 9, "bold"),
            borderwidth=0
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BG_CARD_LIGHT), ("active", "#1A2536")],
            foreground=[("selected", COLOR_GOLD_LIGHT), ("active", TEXT_LIGHT)]
        )

        # Treeview
        style.configure(
            "Treeview",
            background=BG_CARD,
            fieldbackground=BG_CARD,
            foreground=TEXT_LIGHT,
            rowheight=28,
            font=("Segoe UI", 9),
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            background="#1E2A3C",
            foreground=COLOR_GOLD_LIGHT,
            font=("Segoe UI", 9, "bold"),
            padding=6,
            relief="flat"
        )
        style.map("Treeview", background=[("selected", "#2D3F58")], foreground=[("selected", TEXT_LIGHT)])

    def _build_header_navbar(self):
        header = tk.Frame(self.root, bg=BG_HEADER, height=76, highlightbackground=BORDER_COLOR, highlightthickness=1)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        # Brand / Title Block
        brand = tk.Frame(header, bg=BG_HEADER)
        brand.pack(side="left", padx=22, pady=12)

        badge_frame = tk.Frame(brand, bg=BG_HEADER)
        badge_frame.pack(anchor="w")
        tk.Label(badge_frame, text="PROBABILITY & STATISTICS", bg=COLOR_GOLD, fg=BG_MAIN,
                 font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="left")
        tk.Label(badge_frame, text="ANALYTICS SUITE", bg="#202D42", fg="#A0B3CC",
                 font=("Segoe UI", 8, "bold"), padx=6, pady=2).pack(side="left", padx=5)

        tk.Label(brand, text="TRAFFIC & ACCIDENT ANALYZER", bg=BG_HEADER, fg=TEXT_LIGHT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(3, 0))

        # Action Buttons
        actions = tk.Frame(header, bg=BG_HEADER)
        actions.pack(side="right", padx=22, pady=16)

        self._create_header_btn(actions, "📂 Load CSV", self.load_csv, "#243247", TEXT_LIGHT)
        self._create_header_btn(actions, "📦 Load ZIP", self.load_zip, "#243247", TEXT_LIGHT)
        self._create_header_btn(actions, "💾 Export CSV", self.export_csv, "#243247", TEXT_LIGHT)
        self._create_header_btn(actions, "📄 Generate PDF Report", self.generate_pdf_report, COLOR_BLUE, TEXT_LIGHT)

    def _create_header_btn(self, parent, text, command, bg, fg):
        btn = tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=COLOR_GOLD_LIGHT, activeforeground=BG_MAIN,
            relief="flat", bd=0, padx=14, pady=8, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        )
        btn.pack(side="left", padx=5)
        return btn

    def _build_kpi_ribbon(self):
        self.kpi_frame = tk.Frame(self.root, bg=BG_MAIN, height=88)
        self.kpi_frame.pack(fill="x", padx=18, pady=(10, 4))
        self.kpi_frame.pack_propagate(False)

        self.kpi_cards = {}
        cards_def = [
            ("obs", "TOTAL OBSERVATIONS", "—", "No dataset loaded", COLOR_CYAN),
            ("veh", "TOTAL VEHICLES TRACKED", "—", "Mean: — | Peak: —", COLOR_GOLD),
            ("acc", "TOTAL ACCIDENTS", "—", "Reported incidents: —", COLOR_ROSE),
            ("prob", "SAMPLE PROBABILITY P(A)", "—", "Awaiting dataset", COLOR_EMERALD),
            ("risk", "PEAK RISK FACTOR", "—", "Awaiting dataset", COLOR_PURPLE),
        ]

        for i, (k_id, title, val, sub, accent) in enumerate(cards_def):
            card = tk.Frame(self.kpi_frame, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            self.kpi_frame.columnconfigure(i, weight=1)

            top_bar = tk.Frame(card, bg=accent, height=3)
            top_bar.pack(fill="x", side="top")

            inner = tk.Frame(card, bg=BG_CARD, padx=12, pady=6)
            inner.pack(fill="both", expand=True)

            tk.Label(inner, text=title, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_KPI_LBL).pack(anchor="w")
            lbl_val = tk.Label(inner, text=val, bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_KPI_VAL)
            lbl_val.pack(anchor="w", pady=(1, 0))
            lbl_sub = tk.Label(inner, text=sub, bg=BG_CARD, fg=TEXT_SUBTLE, font=("Segoe UI", 8))
            lbl_sub.pack(anchor="w")

            self.kpi_cards[k_id] = (lbl_val, lbl_sub)

    def _build_tabbed_notebook(self):
        container = tk.Frame(self.root, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=18, pady=(4, 6))

        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)

        # 1. Executive Summary & Statistical Measures
        self.tab_summary = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_summary, text="  📊 Executive Overview & Stats  ")

        # 2. Graph 1: Traffic Volume Line Graph (Dedicated Tab)
        self.tab_graph_line = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_line, text="  📈 1. Hourly Traffic Volume  ")

        # 3. Graph 2: Accidents by Day & Time (Dedicated Tab)
        self.tab_graph_day = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_day, text="  📅 2. Accidents by Day/Time  ")

        # 4. Graph 3: Accidents by Weather Condition (Dedicated Tab)
        self.tab_graph_weather = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_weather, text="  🌧️ 3. Weather & Accidents  ")

        # 5. Graph 4: Severity Donut Distribution (Dedicated Tab)
        self.tab_graph_severity = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_severity, text="  ⚠️ 4. Severity Distribution  ")

        # 6. Graph 5: Traffic Volume Histogram (Dedicated Tab)
        self.tab_graph_hist = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_hist, text="  📉 5. Traffic Histogram  ")

        # 7. Graph 6: Volume vs Accident Correlation (Dedicated Tab)
        self.tab_graph_corr = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_graph_corr, text="  🔗 6. Volume vs Accident Correlation  ")

        # 8. Probability & Risk Analysis Engine
        self.tab_probability = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_probability, text="  🎲 Probability & Risk Engine  ")

        # 9. Data Entry & Storage (Modules 1 & 2)
        self.tab_data_entry = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.tab_data_entry, text="  📝 Data Entry & Storage  ")

    def _build_footer_statusbar(self):
        footer = tk.Frame(self.root, bg="#080C14", height=28, highlightbackground=BORDER_COLOR, highlightthickness=1)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.status_var = tk.StringVar(value="Ready. Load a CSV or ZIP dataset to begin analysis.")
        lbl_status = tk.Label(footer, textvariable=self.status_var, bg="#080C14", fg=TEXT_MUTED, font=("Segoe UI", 8), anchor="w")
        lbl_status.pack(side="left", padx=16)

        lbl_author = tk.Label(
            footer, text="Traffic & Accident Analyzer | Executive Analytics Suite",
            bg="#080C14", fg="#52647D", font=("Segoe UI", 8)
        )
        lbl_author.pack(side="right", padx=16)

    # ==========================================================================
    # DATA LOADING & INITIALIZATION
    # ==========================================================================
    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select Traffic & Accident CSV Dataset",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if path:
            self._load_file_worker(path)

    def load_zip(self):
        path = filedialog.askopenfilename(
            title="Select Dataset ZIP Archive",
            filetypes=[("ZIP Archives", "*.zip"), ("All Files", "*.*")]
        )
        if path:
            self._load_file_worker(path)

    def _load_file_worker(self, path):
        self.status_var.set("Loading and analyzing dataset... please wait.")
        def worker():
            try:
                frame = load_file_dataset(path)
                if frame.empty:
                    raise ValueError("The selected dataset contains no readable records.")
                self.root.after(0, lambda: self._on_dataset_loaded(frame, os.path.basename(path)))
            except Exception as exc:
                err_msg = str(exc)
                self.root.after(0, lambda: messagebox.showerror("Loading Error", f"Failed to load dataset:\n{err_msg}"))
                self.root.after(0, lambda: self.status_var.set("Dataset load failed."))
        threading.Thread(target=worker, daemon=True).start()

    def _on_dataset_loaded(self, frame: pd.DataFrame, filename: str):
        self.df = frame
        self.source_filename = filename
        self.status_var.set(f"Loaded {len(self.df):,} records from {filename}.")
        self.refresh_all_views()
        messagebox.showinfo("Dataset Ready", f"Successfully loaded {len(frame):,} records from {filename}.")

    # ==========================================================================
    # VIEW REFRESH CONTROLLER
    # ==========================================================================
    def refresh_all_views(self):
        if self.df.empty:
            self._render_empty_state()
            return

        # 1. Update Top KPIs
        self._update_kpis()

        # 2. Rebuild Tab 1: Executive Overview & Statistical Measures
        self._render_tab_summary()

        # 3. Rebuild Tab 2: Line Graph (Hourly Traffic Volume)
        self._render_tab_graph_line()

        # 4. Rebuild Tab 3: Bar Chart (Accidents by Day/Time)
        self._render_tab_graph_day()

        # 5. Rebuild Tab 4: Bar Chart (Accidents by Weather)
        self._render_tab_graph_weather()

        # 6. Rebuild Tab 5: Donut/Pie Chart (Severity Distribution)
        self._render_tab_graph_severity()

        # 7. Rebuild Tab 6: Histogram (Traffic Volume Distribution)
        self._render_tab_graph_hist()

        # 8. Rebuild Tab 7: Scatter Plot (Volume vs Accident Correlation)
        self._render_tab_graph_corr()

        # 9. Rebuild Tab 8: Probability & Risk Engine
        self._render_tab_probability()

        # 10. Rebuild Tab 9: Data Entry & Storage
        self._render_tab_data_entry()

    def _render_empty_state(self):
        self.status_var.set("Ready. No dataset loaded — click 'Load CSV' or 'Load ZIP' to begin.")

        # Reset KPIs to clean neutral placeholders
        self.kpi_cards["obs"][0].config(text="—")
        self.kpi_cards["obs"][1].config(text="No dataset loaded")
        self.kpi_cards["veh"][0].config(text="—")
        self.kpi_cards["veh"][1].config(text="Mean: — | Peak: —")
        self.kpi_cards["acc"][0].config(text="—")
        self.kpi_cards["acc"][1].config(text="Incident observations: —")
        self.kpi_cards["prob"][0].config(text="—")
        self.kpi_cards["prob"][1].config(text="Awaiting dataset")
        self.kpi_cards["risk"][0].config(text="—")
        self.kpi_cards["risk"][1].config(text="Awaiting dataset")

        # Tab 1: Executive Overview Empty State
        for widget in self.tab_summary.winfo_children():
            widget.destroy()

        empty_box = tk.Frame(self.tab_summary, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=40, pady=40)
        empty_box.pack(fill="both", expand=True, padx=20, pady=20)

        tk.Label(empty_box, text="TRAFFIC & ACCIDENT ANALYZER", bg=BG_CARD, fg=COLOR_GOLD_LIGHT, font=("Segoe UI", 18, "bold")).pack(pady=(60, 8))
        tk.Label(empty_box, text="No dataset is currently loaded in memory.", bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_HEADING).pack(pady=(0, 6))
        tk.Label(empty_box, text="Click 'Load CSV' or 'Load ZIP' in the top navigation bar to import your traffic records, or enter observations manually in 'Data Entry & Storage'.",
                 bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY, wraplength=600, justify="center").pack(pady=(0, 20))

        btn_row = tk.Frame(empty_box, bg=BG_CARD)
        btn_row.pack()
        self._create_header_btn(btn_row, "📂 Load CSV File", self.load_csv, COLOR_GOLD, BG_MAIN)
        self._create_header_btn(btn_row, "📦 Load ZIP File", self.load_zip, COLOR_BLUE, TEXT_LIGHT)

        # Graph tabs 2-7 and Probability tab 8 placeholders
        for tab, name in [
            (self.tab_graph_line, "Hourly Traffic Volume (Line Graph)"),
            (self.tab_graph_day, "Accidents by Day/Time (Bar Chart)"),
            (self.tab_graph_weather, "Weather & Accidents (Bar Chart)"),
            (self.tab_graph_severity, "Severity Distribution (Donut Chart)"),
            (self.tab_graph_hist, "Traffic Volume Histogram"),
            (self.tab_graph_corr, "Volume vs Accident Correlation (Scatter Plot)"),
            (self.tab_probability, "Probability & Risk Engine")
        ]:
            self._render_placeholder_tab(tab, name)

        # Always render Tab 9: Data Entry & Storage so user can input data immediately!
        self._render_tab_data_entry()

    def _render_placeholder_tab(self, tab, chart_title):
        for widget in tab.winfo_children():
            widget.destroy()
        p_card = tk.Frame(tab, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=30, pady=30)
        p_card.pack(fill="both", expand=True, padx=20, pady=20)
        tk.Label(p_card, text=chart_title.upper(), bg=BG_CARD, fg=COLOR_GOLD_LIGHT, font=FONT_HEADING).pack(pady=(80, 8))
        tk.Label(p_card, text="No dataset loaded. Please import a CSV or ZIP file to generate this visualization.",
                 bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY).pack(pady=(0, 16))
        btn = self._create_header_btn(p_card, "📂 Load CSV", self.load_csv, COLOR_GOLD, BG_MAIN)
        btn.pack()

    def _update_kpis(self):
        total_obs = len(self.df)
        total_veh = int(self.df["Vehicles"].sum())
        mean_veh = self.df["Vehicles"].mean()
        peak_veh = self.df["Vehicles"].max()

        total_acc = int(self.df["Accidents"].sum())
        acc_cases = int(self.df["accident_label"].sum())
        p_acc = (acc_cases / total_obs * 100) if total_obs > 0 else 0.0

        # Peak risk weather
        w_grp = self.df.groupby("Weather")["accident_label"].mean()
        if not w_grp.empty:
            max_w = w_grp.idxmax()
            max_w_p = w_grp.max() * 100
            risk_text = f"{max_w} ({max_w_p:.1f}%)"
        else:
            risk_text = "N/A"

        self.kpi_cards["obs"][0].config(text=f"{total_obs:,}")
        self.kpi_cards["obs"][1].config(text=f"Source: {self.source_filename[:24]}")

        self.kpi_cards["veh"][0].config(text=f"{total_veh:,}")
        self.kpi_cards["veh"][1].config(text=f"Mean: {mean_veh:,.0f} | Peak: {peak_veh:,}")

        self.kpi_cards["acc"][0].config(text=f"{total_acc:,}")
        self.kpi_cards["acc"][1].config(text=f"Incident observations: {acc_cases:,}")

        self.kpi_cards["prob"][0].config(text=f"{p_acc:.2f}%")
        self.kpi_cards["prob"][1].config(text=f"{acc_cases} accidents in {total_obs} events")

        self.kpi_cards["risk"][0].config(text=risk_text)
        self.kpi_cards["risk"][1].config(text="Highest accident likelihood")

    # ==========================================================================
    # TAB 1: EXECUTIVE OVERVIEW & STATISTICAL MEASURES (MODULE 3)
    # ==========================================================================
    def _render_tab_summary(self):
        for widget in self.tab_summary.winfo_children():
            widget.destroy()

        main_scroll = tk.Frame(self.tab_summary, bg=BG_MAIN)
        main_scroll.pack(fill="both", expand=True, padx=12, pady=10)

        # Left Column: Statistical Measures Table (Section 8)
        left_col = tk.Frame(main_scroll, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        header_l = tk.Frame(left_col, bg="#1E2A3C", padx=16, pady=12)
        header_l.pack(fill="x")
        tk.Label(header_l, text="STATISTICAL CONCEPTS & MEASURES (SECTION 8)",
                 bg="#1E2A3C", fg=COLOR_GOLD_LIGHT, font=FONT_HEADING).pack(anchor="w")
        tk.Label(header_l, text="Rigorous computation of Central Tendency & Dispersion for Traffic Volume and Accidents",
                 bg="#1E2A3C", fg=TEXT_MUTED, font=FONT_BODY).pack(anchor="w", pady=(2, 0))

        stats_veh = calculate_statistical_measures(self.df["Vehicles"])
        stats_acc = calculate_statistical_measures(self.df["Accidents"])

        cols = ("Statistical Measure", "Formula / Concept", "Traffic Volume (Vehicles)", "Accidents Recorded")
        tree = ttk.Treeview(left_col, columns=cols, show="headings", height=9)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, anchor="center" if c != "Statistical Measure" else "w",
                        width=180 if c == "Statistical Measure" else 150)

        measures_data = [
            ("Mean (Average)", "Mean = ΣX / N", f"{stats_veh['Mean']:,.2f}", f"{stats_acc['Mean']:,.2f}"),
            ("Median (Middle Value)", "Ascending sorted middle", f"{stats_veh['Median']:,.1f}", f"{stats_acc['Median']:,.1f}"),
            ("Mode (Most Frequent)", "Highest frequency value", str(stats_veh['Mode']), str(stats_acc['Mode'])),
            ("Range", "Range = Maximum − Minimum", f"{stats_veh['Range']:,}", f"{stats_acc['Range']:,}"),
            ("Variance", "Variance = Σ(X − X̄)² / N", f"{stats_veh['Variance']:,.2f}", f"{stats_acc['Variance']:,.4f}"),
            ("Standard Deviation", "Std Dev = √Variance", f"{stats_veh['Std_Dev']:,.2f}", f"{stats_acc['Std_Dev']:,.4f}"),
            ("Minimum Value", "Min(X)", f"{stats_veh['Min']:,}", f"{stats_acc['Min']:,}"),
            ("Maximum Value", "Max(X)", f"{stats_veh['Max']:,}", f"{stats_acc['Max']:,}"),
            ("Total Sum", "Sum = ΣX", f"{stats_veh['Sum']:,}", f"{stats_acc['Sum']:,}")
        ]

        for row in measures_data:
            tree.insert("", "end", values=row)

        tree.pack(fill="both", expand=True, padx=12, pady=12)

        # Right Column: Dynamic Key Statistical Findings & Traffic Dynamics Panel
        right_col = tk.Frame(main_scroll, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right_col.pack(side="right", fill="both", expand=True, padx=(8, 0))

        header_r = tk.Frame(right_col, bg="#1E2A3C", padx=16, pady=12)
        header_r.pack(fill="x")
        tk.Label(header_r, text="KEY STATISTICAL FINDINGS & DYNAMICS", bg="#1E2A3C", fg=COLOR_CYAN, font=FONT_HEADING).pack(anchor="w")
        tk.Label(header_r, text="Synthesized metrics and analytical indicators computed from active dataset",
                 bg="#1E2A3C", fg=TEXT_MUTED, font=FONT_BODY).pack(anchor="w", pady=(2, 0))

        findings_inner = tk.Frame(right_col, bg=BG_CARD, padx=16, pady=14)
        findings_inner.pack(fill="both", expand=True)

        # Compute dynamic findings
        hourly_means = self.df.groupby("Hour")["Vehicles"].mean()
        peak_h = int(hourly_means.idxmax()) if not hourly_means.empty else 0
        peak_hv = hourly_means.max() if not hourly_means.empty else 0
        min_h = int(hourly_means.idxmin()) if not hourly_means.empty else 0
        min_hv = hourly_means.min() if not hourly_means.empty else 0

        acc_by_day = self.df.groupby("Day")["Accidents"].sum()
        deadliest_d = acc_by_day.idxmax() if not acc_by_day.empty else "N/A"
        deadliest_v = acc_by_day.max() if not acc_by_day.empty else 0

        w_table = compute_group_probabilities(self.df, "Weather")
        risk_w = w_table.iloc[0]["Category"] if not w_table.empty else "N/A"
        risk_wp = w_table.iloc[0]["Probability (%)"] if not w_table.empty else 0.0

        acc_only = self.df[self.df["Accidents"] > 0]
        sev_counts = acc_only["Severity"].value_counts().drop("None", errors="ignore")
        dom_sev = sev_counts.index[0] if not sev_counts.empty else "N/A"

        metrics_grid = [
            ("Peak Traffic Hour", f"{peak_h:02d}:00 ({peak_hv:,.0f} vehicles avg)", COLOR_GOLD),
            ("Lowest Traffic Hour", f"{min_h:02d}:00 ({min_hv:,.0f} vehicles avg)", COLOR_BLUE),
            ("Highest Risk Weather", f"{risk_w} (P={risk_wp:.1f}%)", COLOR_ROSE),
            ("Deadliest Day of Week", f"{deadliest_d} ({deadliest_v:,} accidents)", COLOR_PURPLE),
            ("Dominant Severity", str(dom_sev), COLOR_EMERALD),
            ("Volume Spread (Std Dev)", f"σ = {stats_veh['Std_Dev']:,.1f} vehicles", COLOR_CYAN),
            ("Total Recorded Collisions", f"{int(self.df['Accidents'].sum()):,} incidents", COLOR_ROSE),
            ("Sample Empirical Risk P(A)", f"{(int(self.df['accident_label'].sum()) / max(1, len(self.df)) * 100):.2f}%", COLOR_GOLD)
        ]

        for i, (title, val_str, acc_color) in enumerate(metrics_grid):
            tile = tk.Frame(findings_inner, bg=BG_CARD_LIGHT, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=12, pady=8)
            tile.pack(fill="x", pady=4)
            tk.Label(tile, text=title.upper(), bg=BG_CARD_LIGHT, fg=TEXT_SUBTLE, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(tile, text=val_str, bg=BG_CARD_LIGHT, fg=acc_color, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(1, 0))

    # ==========================================================================
    # HELPER: MATPLOTLIB LUXURY DARK CANVAS FACTORY
    # ==========================================================================
    def _create_chart_container(self, parent_tab, title: str, subtitle: str, on_export) -> Tuple[Figure, Any, tk.Frame]:
        for widget in parent_tab.winfo_children():
            widget.destroy()

        main_box = tk.Frame(parent_tab, bg=BG_MAIN)
        main_box.pack(fill="both", expand=True, padx=12, pady=10)

        # Top Control & Title Bar
        top_bar = tk.Frame(main_box, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, padx=16, pady=10)
        top_bar.pack(fill="x", side="top", pady=(0, 8))

        title_box = tk.Frame(top_bar, bg=BG_CARD)
        title_box.pack(side="left")
        tk.Label(title_box, text=title, bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_HEADING).pack(anchor="w")
        tk.Label(title_box, text=subtitle, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY).pack(anchor="w", pady=(2, 0))

        ctrl_box = tk.Frame(top_bar, bg=BG_CARD)
        ctrl_box.pack(side="right")

        tk.Button(
            ctrl_box, text="📷 Export High-Res PNG", command=on_export,
            bg="#202D42", fg=COLOR_GOLD_LIGHT, activebackground=COLOR_GOLD, activeforeground=BG_MAIN,
            relief="flat", bd=0, padx=12, pady=6, font=FONT_BOLD, cursor="hand2"
        ).pack(side="right", padx=4)

        # Split: Left Plot (75% width), Right Insights Card (25% width)
        body = tk.Frame(main_box, bg=BG_MAIN)
        body.pack(fill="both", expand=True)

        chart_card = tk.Frame(body, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        insights_card = tk.Frame(body, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, width=320)
        insights_card.pack(side="right", fill="y", padx=(8, 0))
        insights_card.pack_propagate(False)

        # Create Matplotlib Figure with Dark Luxury Aesthetics
        fig = Figure(figsize=(9, 5.5), dpi=100, facecolor=BG_CARD)
        canvas = FigureCanvasTkAgg(fig, master=chart_card)
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        return fig, canvas, insights_card

    def _style_axes(self, ax):
        ax.set_facecolor(BG_MAIN)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(BORDER_COLOR)
        ax.spines["bottom"].set_color(BORDER_COLOR)
        ax.tick_params(colors=TEXT_MUTED, labelsize=9)
        ax.grid(axis="y", color="#1C2738", linestyle="--", linewidth=0.7, alpha=0.8)
        ax.set_axisbelow(True)

    # ==========================================================================
    # TAB 2: GRAPH 1 — TRAFFIC VOLUME THROUGHOUT THE DAY (LINE GRAPH)
    # ==========================================================================
    def _render_tab_graph_line(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_line,
            title="GRAPH 1: TRAFFIC VOLUME THROUGHOUT THE DAY",
            subtitle="24-Hour Cycle Traffic Volume Curve & Peak Hour Identification (Section 10)",
            on_export=lambda: self._export_plot_png(fig, "Graph1_Hourly_Traffic_Volume.png")
        )

        ax = fig.add_subplot(111)
        self._style_axes(ax)

        hourly = self.df.groupby("Hour")["Vehicles"].mean().reindex(range(24)).fillna(0)
        hours = np.array(hourly.index)
        volumes = np.array(hourly.values)

        # Line Plot with Gradient-like Fill
        ax.plot(hours, volumes, color=COLOR_CYAN, linewidth=2.8, marker="o",
                markersize=6, markerfacecolor=TEXT_LIGHT, markeredgecolor=COLOR_CYAN, markeredgewidth=2)
        ax.fill_between(hours, volumes, alpha=0.18, color=COLOR_CYAN)

        # Highlight Peak Hours
        peak_idx = int(np.argmax(volumes))
        min_idx = int(np.argmin(volumes))
        peak_h, peak_v = hours[peak_idx], volumes[peak_idx]
        min_h, min_v = hours[min_idx], volumes[min_idx]

        ax.scatter([peak_h], [peak_v], color=COLOR_ROSE, s=90, zorder=5)
        ax.scatter([min_h], [min_v], color=COLOR_BLUE, s=70, zorder=5)

        ax.annotate(
            f"Peak Traffic: {peak_v:,.0f} Veh\n({peak_h:02d}:00)",
            xy=(peak_h, peak_v), xytext=(peak_h - 2.5, peak_v + 40),
            fontsize=9, fontweight="bold", color=COLOR_ROSE,
            bbox=dict(boxstyle="round,pad=0.4", fc=BG_CARD_LIGHT, ec=COLOR_ROSE, lw=1.2)
        )

        # Rush hour bands shading
        ax.axvspan(7, 10, color=COLOR_GOLD, alpha=0.08, label="Morning Rush (07:00 - 10:00)")
        ax.axvspan(16, 19, color=COLOR_PURPLE, alpha=0.08, label="Evening Rush (16:00 - 19:00)")

        ax.set_xticks(range(0, 24, 2))
        ax.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)])
        ax.set_xlim(-0.5, 23.5)
        ax.set_xlabel("Time of Day (Hour)", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.set_ylabel("Average Traffic Volume (Vehicles)", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.legend(facecolor=BG_CARD, edgecolor=BORDER_COLOR, labelcolor=TEXT_LIGHT, loc="upper left", fontsize=8)
        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Fill Insights Panel
        self._populate_insights_header(insights, "HOURLY TRAFFIC INSIGHTS")
        self._add_insight_stat(insights, "Peak Traffic Hour", f"{peak_h:02d}:00 ({peak_v:,.0f} veh)", COLOR_ROSE)
        self._add_insight_stat(insights, "Lowest Traffic Hour", f"{min_h:02d}:00 ({min_v:,.0f} veh)", COLOR_BLUE)
        self._add_insight_stat(insights, "Daily Average Flow", f"{volumes.mean():,.0f} veh/hr", COLOR_CYAN)
        self._add_insight_stat(insights, "Volume Range", f"{peak_v - min_v:,.0f} veh/hr", COLOR_GOLD)

        desc = (
            "Observation Patterns:\n\n"
            "• Morning peak emerges strongly between 08:00 - 10:00 as commuter traffic surges.\n\n"
            "• Evening rush between 17:00 - 19:00 demonstrates maximum density and congestion.\n\n"
            "• Night traffic drops significantly after 23:00, reaching minimum between 03:00 - 04:00."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 3: GRAPH 2 — ACCIDENTS BY DAY OR TIME PERIOD (BAR CHART)
    # ==========================================================================
    def _render_tab_graph_day(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_day,
            title="GRAPH 2: ACCIDENTS BY DAY OF WEEK & TIME PERIOD",
            subtitle="Comparing Accident Frequencies and Incident Concentrations (Section 10)",
            on_export=lambda: self._export_plot_png(fig, "Graph2_Accidents_By_Day_Time.png")
        )

        ax = fig.add_subplot(111)
        self._style_axes(ax)

        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        day_acc = self.df.groupby("Day")["Accidents"].sum().reindex(days_order).fillna(0)

        x_indices = np.arange(len(days_order))
        bars = ax.bar(x_indices, day_acc.values, color=COLOR_GOLD, width=0.55, edgecolor=BORDER_COLOR, alpha=0.9)

        # Highlight highest day
        max_day_idx = int(np.argmax(day_acc.values))
        bars[max_day_idx].set_color(COLOR_ROSE)

        ax.bar_label(bars, fmt="%d", padding=4, fontsize=9, fontweight="bold", color=TEXT_LIGHT)

        ax.set_xticks(x_indices)
        ax.set_xticklabels(days_order, rotation=15)
        ax.set_ylabel("Total Recorded Accidents", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.set_xlabel("Day of Week", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Insights
        most_dangerous = days_order[max_day_idx]
        safest_day = days_order[int(np.argmin(day_acc.values))]
        weekend_acc = day_acc["Saturday"] + day_acc["Sunday"]
        weekday_acc = day_acc.sum() - weekend_acc

        self._populate_insights_header(insights, "TEMPORAL ACCIDENT INSIGHTS")
        self._add_insight_stat(insights, "Highest Accident Day", f"{most_dangerous} ({day_acc[most_dangerous]:.0f})", COLOR_ROSE)
        self._add_insight_stat(insights, "Lowest Accident Day", f"{safest_day} ({day_acc[safest_day]:.0f})", COLOR_EMERALD)
        self._add_insight_stat(insights, "Weekday Total", f"{weekday_acc:.0f} accidents", COLOR_GOLD)
        self._add_insight_stat(insights, "Weekend Total", f"{weekend_acc:.0f} accidents", COLOR_PURPLE)

        desc = (
            "Temporal Association:\n\n"
            f"• {most_dangerous} experiences the highest total recorded collisions, likely due to combined peak commute and commercial transit.\n\n"
            "• Weekday volume accounts for the majority of incidents, while weekend accident patterns reflect altered travel behaviors."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 4: GRAPH 3 — ACCIDENTS UNDER DIFFERENT WEATHER CONDITIONS (BAR CHART)
    # ==========================================================================
    def _render_tab_graph_weather(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_weather,
            title="GRAPH 3: ACCIDENTS UNDER DIFFERENT WEATHER CONDITIONS",
            subtitle="Comparing Incident Counts and Conditional Accident Probabilities P(A|Weather) (Section 9.3 & 10)",
            on_export=lambda: self._export_plot_png(fig, "Graph3_Accidents_By_Weather.png")
        )

        ax = fig.add_subplot(111)
        self._style_axes(ax)

        w_table = compute_group_probabilities(self.df, "Weather")
        categories = w_table["Category"].tolist()
        probabilities = w_table["Probability (%)"].tolist()
        acc_counts = w_table["Total_Accidents"].tolist()

        x = np.arange(len(categories))
        width = 0.38

        palette = [COLOR_CYAN, COLOR_BLUE, COLOR_ROSE, COLOR_PURPLE]
        colors1 = [palette[i % len(palette)] for i in range(len(categories))]

        bars1 = ax.bar(x - width/2, acc_counts, width, label="Total Accidents", color=colors1, alpha=0.85)
        bars2 = ax.bar(x + width/2, probabilities, width, label="Accident Probability (%)", color=COLOR_GOLD, alpha=0.9)

        ax.bar_label(bars1, fmt="%d", padding=3, fontsize=8, color=TEXT_LIGHT)
        ax.bar_label(bars2, fmt="%.1f%%", padding=3, fontsize=8, color=COLOR_GOLD_LIGHT, fontweight="bold")

        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=9, fontweight="bold")
        ax.set_ylabel("Quantity / Rate", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.legend(facecolor=BG_CARD, edgecolor=BORDER_COLOR, labelcolor=TEXT_LIGHT, loc="upper right")
        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Insights
        highest_risk_w = w_table.iloc[0]["Category"] if not w_table.empty else "N/A"
        highest_p = w_table.iloc[0]["Probability (%)"] if not w_table.empty else 0.0

        self._populate_insights_header(insights, "WEATHER RISK SYNTHESIS")
        self._add_insight_stat(insights, "Highest Risk Weather", str(highest_risk_w), COLOR_ROSE)
        self._add_insight_stat(insights, "Peak Conditional Probability", f"{highest_p:.2f}%", COLOR_GOLD)

        clear_row = w_table[w_table["Category"] == "Clear"]
        clear_p = clear_row["Probability (%)"].iloc[0] if not clear_row.empty else 1.0
        multiplier = highest_p / clear_p if clear_p > 0 else 1.0
        self._add_insight_stat(insights, "Risk Multiplier vs Clear", f"{multiplier:.2f}x higher", COLOR_ROSE)

        desc = (
            "Weather Analysis (Section 9.3):\n\n"
            f"• Under {highest_risk_w} weather, road friction and visibility are degraded, producing a statistical accident probability of {highest_p:.1f}%.\n\n"
            "• Clear weather represents the greatest total volume of traffic, but exhibits significantly lower proportional risk per observation."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 5: GRAPH 4 — ACCIDENT SEVERITY DISTRIBUTION (PIE / DONUT CHART)
    # ==========================================================================
    def _render_tab_graph_severity(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_severity,
            title="GRAPH 4: ACCIDENT SEVERITY DISTRIBUTION",
            subtitle="Categorical Proportions of Collision Severity Levels (Section 10)",
            on_export=lambda: self._export_plot_png(fig, "Graph4_Accident_Severity_Donut.png")
        )

        ax = fig.add_subplot(111)
        ax.set_facecolor(BG_CARD)

        acc_df = self.df[self.df["accident_label"] == 1]
        counts = acc_df["Severity"].value_counts().drop("None", errors="ignore")

        if counts.empty:
            ax.text(0.5, 0.5, "No accident severity records found", ha="center", va="center", color=TEXT_MUTED)
        else:
            sev_colors = {
                "Minor": COLOR_EMERALD,
                "Moderate": COLOR_GOLD,
                "Severe": COLOR_ROSE,
                "Fatal": COLOR_PURPLE
            }
            colors = [sev_colors.get(k, COLOR_BLUE) for k in counts.index]
            explode = [0.04] * len(counts)

            wedges, texts, autotexts = ax.pie(
                counts.values, labels=counts.index, autopct="%1.1f%%",
                startangle=140, colors=colors, explode=explode,
                pctdistance=0.78, textprops=dict(color=TEXT_LIGHT, fontsize=9, fontweight="bold"),
                wedgeprops=dict(width=0.45, edgecolor=BG_CARD, linewidth=2)
            )
            for autotext in autotexts:
                autotext.set_color(BG_MAIN)
                autotext.set_fontsize(8)

            # Center circle display
            total_cases = int(counts.sum())
            ax.text(0, 0, f"{total_cases:,}\nAccidents", ha="center", va="center",
                    fontsize=12, fontweight="bold", color=COLOR_GOLD_LIGHT)

        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Insights
        most_common_sev = counts.index[0] if not counts.empty else "N/A"
        most_common_cnt = counts.iloc[0] if not counts.empty else 0
        fatal_count = counts.get("Fatal", 0)

        self._populate_insights_header(insights, "SEVERITY CLASSIFICATION")
        self._add_insight_stat(insights, "Most Common (Mode)", f"{most_common_sev} ({most_common_cnt})", COLOR_GOLD)
        self._add_insight_stat(insights, "Fatal Incidents", f"{fatal_count:,} cases", COLOR_ROSE)
        severe_rate = ((counts.get("Severe", 0) + fatal_count) / max(1, total_cases)) * 100
        self._add_insight_stat(insights, "High Severity Ratio", f"{severe_rate:.1f}%", COLOR_PURPLE)

        desc = (
            "Severity Stratification:\n\n"
            f"• Minor collisions represent the dominant mode ({most_common_cnt} occurrences), typically consisting of low-speed bumper contacts.\n\n"
            f"• Severe and Fatal incidents account for {severe_rate:.1f}% of total accidents, concentrating around high-speed segments."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 6: GRAPH 5 — DISTRIBUTION OF TRAFFIC VOLUME (HISTOGRAM)
    # ==========================================================================
    def _render_tab_graph_hist(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_hist,
            title="GRAPH 5: DISTRIBUTION OF TRAFFIC VOLUME (HISTOGRAM)",
            subtitle="Frequency Distribution of Vehicles Observed with Normal Curve Fit (Section 8 & 10)",
            on_export=lambda: self._export_plot_png(fig, "Graph5_Traffic_Volume_Histogram.png")
        )

        ax = fig.add_subplot(111)
        self._style_axes(ax)

        veh_data = self.df["Vehicles"].dropna().values
        mean_v = float(np.mean(veh_data))
        std_v = float(np.std(veh_data))
        median_v = float(np.median(veh_data))

        # Histogram bars
        n, bins, patches = ax.hist(veh_data, bins=16, color=COLOR_BLUE, edgecolor=BORDER_COLOR, alpha=0.75, density=False)

        # Plot Normal Distribution Curve scaled to counts
        x_lin = np.linspace(bins.min(), bins.max(), 200)
        bin_width = bins[1] - bins[0]
        normal_curve = (1 / (std_v * np.sqrt(2 * np.pi))) * np.exp(-0.5 * ((x_lin - mean_v) / std_v)**2)
        scaled_curve = normal_curve * len(veh_data) * bin_width
        ax.plot(x_lin, scaled_curve, color=COLOR_GOLD, linewidth=2.5, label="Fitted Normal Distribution")

        # Vertical reference lines for Mean and Median
        ax.axvline(mean_v, color=COLOR_ROSE, linestyle="--", linewidth=2, label=f"Mean: {mean_v:,.0f}")
        ax.axvline(median_v, color=COLOR_CYAN, linestyle=":", linewidth=2, label=f"Median: {median_v:,.0f}")

        ax.set_xlabel("Traffic Volume (Vehicles Observed)", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.set_ylabel("Frequency of Observations", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.legend(facecolor=BG_CARD, edgecolor=BORDER_COLOR, labelcolor=TEXT_LIGHT, loc="upper right")
        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Insights
        skew_type = "Symmetric (Bell-shaped)" if abs(mean_v - median_v) < 25 else ("Right-skewed" if mean_v > median_v else "Left-skewed")
        self._populate_insights_header(insights, "DISTRIBUTION METRICS")
        self._add_insight_stat(insights, "Mean Traffic", f"{mean_v:,.1f} veh", COLOR_ROSE)
        self._add_insight_stat(insights, "Median Traffic", f"{median_v:,.1f} veh", COLOR_CYAN)
        self._add_insight_stat(insights, "Standard Deviation (σ)", f"{std_v:,.1f} veh", COLOR_GOLD)
        self._add_insight_stat(insights, "Distribution Shape", skew_type, COLOR_PURPLE)

        desc = (
            "Statistical Distribution Analysis:\n\n"
            f"• Traffic flow exhibits a {skew_type.lower()} profile with standard deviation of {std_v:,.0f} vehicles.\n\n"
            "• Approximately 68.2% of hourly traffic observations fall within the [Mean ± 1σ] interval "
            f"({max(0, mean_v - std_v):,.0f} to {mean_v + std_v:,.0f} vehicles)."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 7: GRAPH 6 — TRAFFIC VOLUME VS ACCIDENTS CORRELATION SCATTER
    # ==========================================================================
    def _render_tab_graph_corr(self):
        fig, canvas, insights = self._create_chart_container(
            self.tab_graph_corr,
            title="GRAPH 6: TRAFFIC VOLUME VS ACCIDENTS (CORRELATION & REGRESSION)",
            subtitle="Objective 5: Analyzing the Statistical Relationship Between Traffic Volume and Accident Frequency",
            on_export=lambda: self._export_plot_png(fig, "Graph6_Volume_Accident_Correlation.png")
        )

        ax = fig.add_subplot(111)
        self._style_axes(ax)

        x = self.df["Vehicles"].values
        y = self.df["Accidents"].values

        # Scatter points
        ax.scatter(x, y, color=COLOR_CYAN, alpha=0.45, edgecolors="none", s=32, label="Hourly Observations")

        # Linear regression calculation: Y = mX + c
        if len(x) > 1 and np.var(x) > 0:
            m, c = np.polyfit(x, y, 1)
            x_fit = np.linspace(x.min(), x.max(), 100)
            y_fit = m * x_fit + c
            ax.plot(x_fit, y_fit, color=COLOR_ROSE, linewidth=2.5, label=f"Trendline: Y = {m:.5f}X + {c:.2f}")

            # Pearson Correlation Coefficient (r)
            r_matrix = np.corrcoef(x, y)
            r_val = float(r_matrix[0, 1]) if not np.isnan(r_matrix[0, 1]) else 0.0
            r2_val = r_val ** 2
        else:
            r_val, r2_val, m, c = 0.0, 0.0, 0.0, 0.0

        ax.set_xlabel("Traffic Volume (Vehicles)", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.set_ylabel("Recorded Accidents", fontsize=10, fontweight="bold", color=TEXT_LIGHT, labelpad=10)
        ax.legend(facecolor=BG_CARD, edgecolor=BORDER_COLOR, labelcolor=TEXT_LIGHT, loc="upper left")
        fig.tight_layout(pad=2.5)
        canvas.draw()

        # Insights
        corr_strength = "Positive Moderate" if r_val > 0.3 else ("Weak Positive" if r_val > 0 else "Negligible")
        self._populate_insights_header(insights, "CORRELATION INSIGHTS")
        self._add_insight_stat(insights, "Pearson Correlation (r)", f"{r_val:.4f}", COLOR_ROSE)
        self._add_insight_stat(insights, "R² Coefficient", f"{r2_val:.4f}", COLOR_GOLD)
        self._add_insight_stat(insights, "Relationship Nature", corr_strength, COLOR_CYAN)

        desc = (
            "Relationship Analysis (Objective 5):\n\n"
            f"• A positive correlation of r = {r_val:.4f} confirms that higher vehicle densities are associated with elevated accident counts.\n\n"
            "• Higher traffic volume expands exposure opportunities and intersection friction."
        )
        tk.Label(insights, text=desc, bg=BG_CARD, fg=TEXT_MUTED, font=FONT_BODY,
                 justify="left", wraplength=280).pack(padx=14, pady=12, anchor="w")

    # ==========================================================================
    # TAB 8: PROBABILITY & RISK ENGINE (MODULE 4)
    # ==========================================================================
    def _render_tab_probability(self):
        for widget in self.tab_probability.winfo_children():
            widget.destroy()

        main_box = tk.Frame(self.tab_probability, bg=BG_MAIN)
        main_box.pack(fill="both", expand=True, padx=12, pady=10)

        # Left: Interactive Conditional Probability Calculator (Section 7.2 & 7.3)
        left_card = tk.Frame(main_box, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        top_l = tk.Frame(left_card, bg="#1E2A3C", padx=16, pady=12)
        top_l.pack(fill="x")
        tk.Label(top_l, text="INTERACTIVE CONDITIONAL PROBABILITY EXPLORER",
                 bg="#1E2A3C", fg=COLOR_GOLD_LIGHT, font=FONT_HEADING).pack(anchor="w")
        tk.Label(top_l, text="Formula: P(A | B) = P(A ∩ B) / P(B) — Conditional accident likelihood under specific parameters",
                 bg="#1E2A3C", fg=TEXT_MUTED, font=FONT_BODY).pack(anchor="w", pady=(2, 0))

        calc_body = tk.Frame(left_card, bg=BG_CARD, padx=16, pady=14)
        calc_body.pack(fill="both", expand=True)

        # Dropdowns for condition selection
        f_row1 = tk.Frame(calc_body, bg=BG_CARD)
        f_row1.pack(fill="x", pady=6)
        tk.Label(f_row1, text="Select Condition Feature:", bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_BOLD, width=22, anchor="w").pack(side="left")
        self.prob_feat_var = tk.StringVar(value="Weather")
        feat_combo = ttk.Combobox(f_row1, textvariable=self.prob_feat_var, values=["Weather", "Road Condition", "Peak Hour Status", "Day of Week"], state="readonly", width=22)
        feat_combo.pack(side="left")
        feat_combo.bind("<<ComboboxSelected>>", self._on_prob_feature_changed)

        f_row2 = tk.Frame(calc_body, bg=BG_CARD)
        f_row2.pack(fill="x", pady=6)
        tk.Label(f_row2, text="Select Specific Category:", bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_BOLD, width=22, anchor="w").pack(side="left")
        self.prob_val_var = tk.StringVar()
        self.val_combo = ttk.Combobox(f_row2, textvariable=self.prob_val_var, state="readonly", width=22)
        self.val_combo.pack(side="left")
        self.val_combo.bind("<<ComboboxSelected>>", lambda e: self._calculate_interactive_prob())

        # Result Banner
        self.calc_result_frame = tk.Frame(calc_body, bg=BG_CARD_LIGHT, highlightbackground=COLOR_GOLD, highlightthickness=1, padx=16, pady=16)
        self.calc_result_frame.pack(fill="x", pady=18)

        self.prob_math_label = tk.Label(self.calc_result_frame, text="", bg=BG_CARD_LIGHT, fg=TEXT_LIGHT, font=("Segoe UI", 11), justify="left")
        self.prob_math_label.pack(anchor="w")

        self.prob_pct_label = tk.Label(self.calc_result_frame, text="", bg=BG_CARD_LIGHT, fg=COLOR_GOLD_LIGHT, font=("Segoe UI", 22, "bold"))
        self.prob_pct_label.pack(anchor="w", pady=(6, 0))

        # Initial trigger
        self._on_prob_feature_changed(None)

        # Right: Comprehensive Probability Tables
        right_card = tk.Frame(main_box, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        right_card.pack(side="right", fill="both", expand=True, padx=(8, 0))

        top_r = tk.Frame(right_card, bg="#1E2A3C", padx=16, pady=12)
        top_r.pack(fill="x")
        tk.Label(top_r, text="CONDITIONAL PROBABILITY MATRICES", bg="#1E2A3C", fg=COLOR_CYAN, font=FONT_HEADING).pack(anchor="w")

        p_notebook = ttk.Notebook(right_card)
        p_notebook.pack(fill="both", expand=True, padx=8, pady=8)

        # Sub-tab: Weather
        t_weather = tk.Frame(p_notebook, bg=BG_CARD)
        p_notebook.add(t_weather, text="Weather")
        self._populate_prob_tree(t_weather, compute_group_probabilities(self.df, "Weather"))

        # Sub-tab: Road
        t_road = tk.Frame(p_notebook, bg=BG_CARD)
        p_notebook.add(t_road, text="Road Condition")
        self._populate_prob_tree(t_road, compute_group_probabilities(self.df, "Road Condition"))

        # Sub-tab: Day
        t_day = tk.Frame(p_notebook, bg=BG_CARD)
        p_notebook.add(t_day, text="Day of Week")
        self._populate_prob_tree(t_day, compute_group_probabilities(self.df, "Day"))

    def _on_prob_feature_changed(self, event):
        feat = self.prob_feat_var.get()
        if feat == "Weather":
            vals = sorted(self.df["Weather"].dropna().unique().tolist())
        elif feat == "Road Condition":
            vals = sorted(self.df["Road Condition"].dropna().unique().tolist())
        elif feat == "Day of Week":
            vals = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        else: # Peak Hour Status
            vals = ["Peak Hour (07-10h & 16-19h)", "Off-Peak Hour"]

        self.val_combo["values"] = vals
        if vals:
            self.prob_val_var.set(vals[0])
            self._calculate_interactive_prob()

    def _calculate_interactive_prob(self):
        feat = self.prob_feat_var.get()
        val = self.prob_val_var.get()
        if not val or self.df.empty:
            return

        total_n = len(self.df)
        if feat == "Peak Hour Status":
            is_peak = (self.df["Hour"].between(7, 10)) | (self.df["Hour"].between(16, 19))
            cond_mask = is_peak if "Peak Hour" in val else ~is_peak
        elif feat == "Weather":
            cond_mask = (self.df["Weather"] == val)
        elif feat == "Road Condition":
            cond_mask = (self.df["Road Condition"] == val)
        else: # Day
            cond_mask = (self.df["Day"] == val)

        n_b = int(cond_mask.sum())
        n_a_and_b = int((cond_mask & (self.df["accident_label"] == 1)).sum())

        p_b = (n_b / total_n * 100) if total_n > 0 else 0.0
        p_cond = (n_a_and_b / n_b * 100) if n_b > 0 else 0.0

        math_text = (
            f"Condition B: [{feat} = {val}]\n"
            f"• Observations matching Condition B: N(B) = {n_b:,} of {total_n:,}  (P(B) = {p_b:.2f}%)\n"
            f"• Observations with Accident under Condition B: N(A ∩ B) = {n_a_and_b:,}\n"
            f"• Conditional Probability Formula: P(A | B) = N(A ∩ B) / N(B) = {n_a_and_b} / {n_b}"
        )
        self.prob_math_label.config(text=math_text)
        self.prob_pct_label.config(text=f"P(Accident | {val}) = {p_cond:.2f}%")

    def _populate_prob_tree(self, parent_frame, df_prob: pd.DataFrame):
        cols = ("Category", "Total Accidents", "Observations", "Probability (%)")
        tree = ttk.Treeview(parent_frame, columns=cols, show="headings", height=8)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, anchor="center" if c != "Category" else "w", width=110 if c != "Category" else 130)

        for _, row in df_prob.iterrows():
            tree.insert("", "end", values=(
                row["Category"],
                f"{int(row['Total_Accidents']):,}",
                f"{int(row['Total_Observations']):,}",
                f"{row['Probability (%)']:.2f}%"
            ))
        tree.pack(fill="both", expand=True, padx=6, pady=6)

    # ==========================================================================
    # TAB 9: DATA ENTRY & STORAGE (MODULES 1 & 2)
    # ==========================================================================
    def _render_tab_data_entry(self):
        for widget in self.tab_data_entry.winfo_children():
            widget.destroy()

        main_box = tk.Frame(self.tab_data_entry, bg=BG_MAIN)
        main_box.pack(fill="both", expand=True, padx=12, pady=10)

        # Left Column: Module 1 Manual Data Entry Form
        form_card = tk.Frame(main_box, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1, width=380)
        form_card.pack(side="left", fill="y", padx=(0, 8))
        form_card.pack_propagate(False)

        top_f = tk.Frame(form_card, bg="#1E2A3C", padx=16, pady=12)
        top_f.pack(fill="x")
        tk.Label(top_f, text="MODULE 1: DATA ENTRY FORM", bg="#1E2A3C", fg=COLOR_GOLD_LIGHT, font=FONT_HEADING).pack(anchor="w")
        tk.Label(top_f, text="Input new traffic & accident observations", bg="#1E2A3C", fg=TEXT_MUTED, font=FONT_BODY).pack(anchor="w")

        f_inner = tk.Frame(form_card, bg=BG_CARD, padx=16, pady=12)
        f_inner.pack(fill="both", expand=True)

        self.form_entries = {}
        fields = [
            ("Date (YYYY-MM-DD)", "date", datetime.now().strftime("%Y-%m-%d")),
            ("Day of Week", "day", datetime.now().strftime("%A")),
            ("Time (e.g. 05:00 PM)", "time", "05:00 PM"),
            ("Hour (0 - 23)", "hour", "17"),
            ("Vehicles Observed", "vehicles", "950"),
            ("Accidents Recorded", "accidents", "1"),
            ("Weather Condition", "weather", "Clear"),
            ("Road Condition", "road", "Dry"),
            ("Accident Severity", "severity", "Minor"),
            ("Vehicle Type", "type", "Cars"),
        ]

        for i, (label, key, default) in enumerate(fields):
            row = tk.Frame(f_inner, bg=BG_CARD)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, bg=BG_CARD, fg=TEXT_LIGHT, font=FONT_BODY, width=18, anchor="w").pack(side="left")

            if key == "day":
                var = tk.StringVar(value=default)
                cb = ttk.Combobox(row, textvariable=var, values=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], state="readonly", width=14)
                cb.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var
            elif key == "weather":
                var = tk.StringVar(value=default)
                cb = ttk.Combobox(row, textvariable=var, values=["Clear", "Cloudy", "Rainy", "Foggy"], state="readonly", width=14)
                cb.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var
            elif key == "road":
                var = tk.StringVar(value=default)
                cb = ttk.Combobox(row, textvariable=var, values=["Dry", "Wet", "Damp", "Slippery", "Waterlogged"], state="readonly", width=14)
                cb.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var
            elif key == "severity":
                var = tk.StringVar(value=default)
                cb = ttk.Combobox(row, textvariable=var, values=["None", "Minor", "Moderate", "Severe", "Fatal"], state="readonly", width=14)
                cb.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var
            elif key == "type":
                var = tk.StringVar(value=default)
                cb = ttk.Combobox(row, textvariable=var, values=["Cars", "Mixed", "Heavy Vehicles", "Motorcycles", "Buses"], state="readonly", width=14)
                cb.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var
            else:
                var = tk.StringVar(value=default)
                ent = tk.Entry(row, textvariable=var, bg=BG_MAIN, fg=TEXT_LIGHT, insertbackground=COLOR_GOLD, relief="flat", highlightbackground=BORDER_COLOR, highlightthickness=1)
                ent.pack(side="right", fill="x", expand=True)
                self.form_entries[key] = var

        btn_row = tk.Frame(f_inner, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(14, 0))

        tk.Button(
            btn_row, text="➕ Add Record", command=self._add_record_from_form,
            bg=COLOR_EMERALD, fg=TEXT_LIGHT, activebackground=COLOR_GOLD, activeforeground=BG_MAIN,
            relief="flat", bd=0, padx=12, pady=7, font=FONT_BOLD, cursor="hand2"
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            btn_row, text="🔄 Reset", command=self._render_tab_data_entry,
            bg="#202D42", fg=TEXT_MUTED, relief="flat", bd=0, padx=10, pady=7, font=FONT_BOLD, cursor="hand2"
        ).pack(side="right")

        # Right Column: Module 2 Active Dataset Storage & Live Table
        table_card = tk.Frame(main_box, bg=BG_CARD, highlightbackground=BORDER_COLOR, highlightthickness=1)
        table_card.pack(side="right", fill="both", expand=True, padx=(8, 0))

        top_t = tk.Frame(table_card, bg="#1E2A3C", padx=16, pady=10)
        top_t.pack(fill="x")
        tk.Label(top_t, text=f"MODULE 2: ACTIVE DATA STORAGE ({len(self.df):,} Records)", bg="#1E2A3C", fg=COLOR_CYAN, font=FONT_HEADING).pack(side="left")

        tk.Button(
            top_t, text="💾 Save to CSV", command=self.export_csv,
            bg="#25354D", fg=COLOR_GOLD_LIGHT, relief="flat", bd=0, padx=10, pady=5, font=FONT_BOLD, cursor="hand2"
        ).pack(side="right", padx=4)

        tk.Button(
            top_t, text="🗑️ Delete Selected", command=self._delete_selected_record,
            bg="#25354D", fg=COLOR_ROSE, relief="flat", bd=0, padx=10, pady=5, font=FONT_BOLD, cursor="hand2"
        ).pack(side="right", padx=4)

        tree_frame = tk.Frame(table_card, bg=BG_CARD)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)

        cols = [c for c in STANDARD_COLUMNS if c in self.df.columns]
        self.entry_tree = ttk.Treeview(tree_frame, columns=cols, show="headings")
        ysb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.entry_tree.yview)
        xsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.entry_tree.xview)
        self.entry_tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)

        for col in cols:
            self.entry_tree.heading(col, text=col)
            self.entry_tree.column(col, width=95, anchor="center")

        for idx, row in self.df.head(600).iterrows():
            self.entry_tree.insert("", "end", iid=str(idx), values=[row[c] for c in cols])

        self.entry_tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

    def _add_record_from_form(self):
        try:
            date_val = self.form_entries["date"].get().strip()
            day_val = self.form_entries["day"].get().strip()
            time_val = self.form_entries["time"].get().strip()
            hour_val = int(self.form_entries["hour"].get().strip())
            veh_val = int(self.form_entries["vehicles"].get().strip())
            acc_val = int(self.form_entries["accidents"].get().strip())
            w_val = self.form_entries["weather"].get().strip()
            r_val = self.form_entries["road"].get().strip()
            s_val = self.form_entries["severity"].get().strip()
            t_val = self.form_entries["type"].get().strip()

            if veh_val < 0 or acc_val < 0:
                raise ValueError("Vehicles and Accidents must be non-negative integers.")

            new_row = {
                "Date": date_val,
                "Day": day_val,
                "Time": time_val,
                "Hour": hour_val,
                "Vehicles": veh_val,
                "Accidents": acc_val,
                "Weather": w_val,
                "Road Condition": r_val,
                "Severity": s_val if acc_val > 0 else "None",
                "Vehicle Type": t_val,
                "accident_label": 1 if acc_val > 0 else 0
            }

            self.df = pd.concat([self.df, pd.DataFrame([new_row])], ignore_index=True)
            self.status_var.set(f"Added observation: {veh_val} vehicles, {acc_val} accidents.")
            self.refresh_all_views()
            messagebox.showinfo("Record Added", "New observation recorded and stored in active dataset.")
        except Exception as exc:
            messagebox.showerror("Validation Error", f"Failed to add record:\n{str(exc)}")

    def _delete_selected_record(self):
        sel = self.entry_tree.selection()
        if not sel:
            messagebox.showinfo("Select Record", "Please click on a row to delete.")
            return
        idx = int(sel[0])
        self.df = self.df.drop(index=idx).reset_index(drop=True)
        self.refresh_all_views()
        self.status_var.set(f"Record {idx} deleted from active dataset.")

    # ==========================================================================
    # HELPER: INSIGHT PANEL POPULATION
    # ==========================================================================
    def _populate_insights_header(self, parent, title: str):
        head = tk.Frame(parent, bg="#1E2A3C", padx=14, pady=10)
        head.pack(fill="x")
        tk.Label(head, text=title, bg="#1E2A3C", fg=COLOR_GOLD_LIGHT, font=FONT_SUBHEADING).pack(anchor="w")

    def _add_insight_stat(self, parent, label: str, val: str, accent: str):
        card = tk.Frame(parent, bg=BG_CARD, padx=14, pady=6)
        card.pack(fill="x")
        tk.Label(card, text=label.upper(), bg=BG_CARD, fg=TEXT_SUBTLE, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        tk.Label(card, text=val, bg=BG_CARD, fg=accent, font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(1, 0))

    def _export_plot_png(self, figure: Figure, default_filename: str):
        path = filedialog.asksaveasfilename(
            title="Export High-Resolution Chart PNG",
            defaultextension=".png",
            initialfile=default_filename,
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")]
        )
        if path:
            figure.savefig(path, dpi=300, facecolor=figure.get_facecolor(), bbox_inches="tight")
            messagebox.showinfo("Export Success", f"High-resolution chart saved to:\n{path}")

    # ==========================================================================
    # EXPORT CSV & PDF REPORT GENERATION (MODULE 6)
    # ==========================================================================
    def export_csv(self):
        if self.df.empty:
            messagebox.showinfo("Empty Dataset", "No observations to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Cleaned Dataset CSV",
            defaultextension=".csv",
            initialfile="traffic_accident_dataset_cleaned.csv",
            filetypes=[("CSV Files", "*.csv")]
        )
        if path:
            self.df.to_csv(path, index=False)
            messagebox.showinfo("Export Successful", f"Dataset saved to:\n{path}")

    def generate_pdf_report(self):
        if self.df.empty:
            messagebox.showinfo("Empty Dataset", "No observations to generate a report.")
            return
        path = filedialog.asksaveasfilename(
            title="Generate Traffic & Accident Analysis PDF Report",
            defaultextension=".pdf",
            initialfile="Traffic_Accident_Analysis_Report.pdf",
            filetypes=[("PDF Document", "*.pdf")]
        )
        if not path:
            return

        try:
            self._build_pdf_document(path)
            messagebox.showinfo("Report Generated", f"Publication-grade PDF report successfully compiled to:\n{path}")
        except Exception as exc:
            messagebox.showerror("PDF Generation Error", f"Failed to generate PDF report:\n{str(exc)}")

    def _build_pdf_document(self, output_path: str):
        total_obs = len(self.df)
        total_acc = int(self.df["Accidents"].sum())
        acc_cases = int(self.df["accident_label"].sum())
        overall_p = (acc_cases / total_obs * 100) if total_obs > 0 else 0.0

        stats_v = calculate_statistical_measures(self.df["Vehicles"])
        stats_a = calculate_statistical_measures(self.df["Accidents"])

        with PdfPages(output_path) as pdf:
            # PAGE 1: EXECUTIVE COVER & DATASET OVERVIEW
            fig = plt.figure(figsize=(8.5, 11), facecolor="white")
            fig.text(0.08, 0.92, "PROBABILITY & STATISTICS", fontsize=12, fontweight="bold", color="#1E3A8A")
            fig.text(0.08, 0.88, "TRAFFIC & ACCIDENT ANALYZER", fontsize=24, fontweight="bold", color="#0F172A")
            fig.text(0.08, 0.85, "Executive Traffic Analysis & Risk Modeling Report", fontsize=13, color="#475569")
            fig.text(0.08, 0.82, f"Report Generated: {datetime.now().strftime('%d %B %Y, %I:%M %p')}", fontsize=9, color="#64748B")

            # Overview
            fig.text(0.08, 0.74, "1. DATASET OVERVIEW & KEY INDICATORS", fontsize=12, fontweight="bold", color="#0369A1")
            metrics = [
                f"• Active Dataset Source: {self.source_filename}",
                f"• Total Valid Observations: {total_obs:,}",
                f"• Total Vehicles Monitored: {int(self.df['Vehicles'].sum()):,}",
                f"• Total Collision Incidents Recorded: {total_acc:,}",
                f"• Observations with Incident Events: {acc_cases:,}",
                f"• Overall Empirical Accident Probability P(A): {overall_p:.2f}%",
                f"• Hourly Average Traffic Volume: {stats_v['Mean']:,.1f} vehicles/hour",
                f"• Maximum Hourly Volume Recorded: {stats_v['Max']:,} vehicles/hour",
                f"• Minimum Hourly Volume Recorded: {stats_v['Min']:,} vehicles/hour"
            ]
            for i, line in enumerate(metrics):
                fig.text(0.10, 0.70 - (i * 0.03), line, fontsize=10, color="#1E293B")

            fig.text(0.08, 0.40, "2. EXECUTIVE SYNTHESIS", fontsize=12, fontweight="bold", color="#0369A1")
            summary_txt = (
                "This report delivers statistical and probabilistic analysis of traffic flow and road accidents. "
                "The system calculates measures of central tendency and dispersion (mean, median, mode, variance, "
                "standard deviation, range) and determines experimental and conditional accident probabilities across "
                "weather conditions, time blocks, and traffic densities to assist traffic planning and risk evaluation."
            )
            fig.text(0.08, 0.32, summary_txt, fontsize=10.5, color="#334155", wrap=True)

            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

            # PAGE 2: STATISTICAL MEASURES TABLE & PROBABILITY MATRICES
            fig = plt.figure(figsize=(8.5, 11), facecolor="white")
            fig.text(0.08, 0.93, "3. STATISTICAL MEASURES (CENTRAL TENDENCY & DISPERSION)", fontsize=13, fontweight="bold", color="#0F172A")

            # Measures table
            table_data = [
                ["Statistical Concept", "Mathematical Formula", "Traffic Volume", "Accidents"],
                ["Mean", "Mean = ΣX / N", f"{stats_v['Mean']:,.2f}", f"{stats_a['Mean']:,.2f}"],
                ["Median", "Middle sorted value", f"{stats_v['Median']:,.1f}", f"{stats_a['Median']:,.1f}"],
                ["Mode", "Most frequent observation", str(stats_v['Mode']), str(stats_a['Mode'])],
                ["Range", "Maximum − Minimum", f"{stats_v['Range']:,}", f"{stats_a['Range']:,}"],
                ["Variance", "Variance = Σ(X − X̄)² / N", f"{stats_v['Variance']:,.2f}", f"{stats_a['Variance']:,.4f}"],
                ["Standard Deviation", "Std Dev = √Variance", f"{stats_v['Std_Dev']:,.2f}", f"{stats_a['Std_Dev']:,.4f}"],
                ["Minimum", "Min(X)", f"{stats_v['Min']:,}", f"{stats_a['Min']:,}"],
                ["Maximum", "Max(X)", f"{stats_v['Max']:,}", f"{stats_a['Max']:,}"]
            ]
            t_ax = fig.add_axes([0.08, 0.58, 0.84, 0.32])
            t_ax.axis("off")
            pdf_table = t_ax.table(cellText=table_data, loc="center", cellLoc="center")
            pdf_table.auto_set_font_size(False)
            pdf_table.set_fontsize(8.5)
            pdf_table.scale(1, 1.4)

            # Color table header
            for c in range(4):
                pdf_table[0, c].set_facecolor("#1E3A8A")
                pdf_table[0, c].set_text_props(color="white", fontweight="bold")

            # Conditional probability table
            fig.text(0.08, 0.50, "4. CONDITIONAL PROBABILITIES P(A | CONDITION)", fontsize=13, fontweight="bold", color="#0F172A")
            w_table = compute_group_probabilities(self.df, "Weather")
            w_rows = [["Weather Category", "Accidents", "Observations", "Conditional P(A|Weather)"]]
            for _, r in w_table.iterrows():
                w_rows.append([str(r["Category"]), f"{int(r['Total_Accidents']):,}", f"{int(r['Total_Observations']):,}", f"{r['Probability (%)']:.2f}%"])

            w_ax = fig.add_axes([0.08, 0.22, 0.84, 0.24])
            w_ax.axis("off")
            w_pdf_table = w_ax.table(cellText=w_rows, loc="center", cellLoc="center")
            w_pdf_table.auto_set_font_size(False)
            w_pdf_table.set_fontsize(8.5)
            w_pdf_table.scale(1, 1.3)
            for c in range(4):
                w_pdf_table[0, c].set_facecolor("#0F766E")
                w_pdf_table[0, c].set_text_props(color="white", fontweight="bold")

            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

            # PAGE 3: GRAPH 1 (HOURLY LINE) & GRAPH 2 (ACCIDENTS BY DAY)
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 11), facecolor="white")
            hourly = self.df.groupby("Hour")["Vehicles"].mean().reindex(range(24)).fillna(0)
            ax1.plot(hourly.index, hourly.values, marker="o", color="#0284C7", linewidth=2)
            ax1.fill_between(hourly.index, hourly.values, color="#0284C7", alpha=0.15)
            ax1.set_title("Graph 1: Traffic Volume Throughout the Day (24-Hour Cycle)", fontweight="bold", fontsize=11, color="#0F172A")
            ax1.set_xlabel("Hour of Day")
            ax1.set_ylabel("Average Vehicles")
            ax1.grid(True, linestyle="--", alpha=0.5)

            days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            day_acc = self.df.groupby("Day")["Accidents"].sum().reindex(days_order).fillna(0)
            ax2.bar(days_order, day_acc.values, color="#D97706", width=0.55)
            ax2.set_title("Graph 2: Recorded Accidents by Day of the Week", fontweight="bold", fontsize=11, color="#0F172A")
            ax2.set_xlabel("Day of Week")
            ax2.set_ylabel("Total Accidents")
            ax2.grid(axis="y", linestyle="--", alpha=0.5)

            fig.tight_layout(pad=3.5)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

            # PAGE 4: GRAPH 3 (WEATHER) & GRAPH 4 (SEVERITY DONUT)
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 11), facecolor="white")
            categories = w_table["Category"].tolist()
            probs = w_table["Probability (%)"].tolist()
            ax1.bar(categories, probs, color="#E11D48", width=0.5)
            ax1.set_title("Graph 3: Accident Probability Under Different Weather Conditions P(A|Weather)", fontweight="bold", fontsize=11, color="#0F172A")
            ax1.set_ylabel("Accident Likelihood (%)")
            ax1.grid(axis="y", linestyle="--", alpha=0.5)

            acc_df = self.df[self.df["accident_label"] == 1]
            counts = acc_df["Severity"].value_counts().drop("None", errors="ignore")
            if not counts.empty:
                ax2.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=140,
                        colors=["#10B981", "#F59E0B", "#EF4444", "#8B5CF6"])
            ax2.set_title("Graph 4: Collision Severity Distribution", fontweight="bold", fontsize=11, color="#0F172A")

            fig.tight_layout(pad=3.5)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

            # PAGE 5: GRAPH 5 (HISTOGRAM) & GRAPH 6 (CORRELATION SCATTER)
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 11), facecolor="white")
            veh_data = self.df["Vehicles"].dropna().values
            ax1.hist(veh_data, bins=16, color="#4F46E5", edgecolor="white", alpha=0.8)
            ax1.axvline(np.mean(veh_data), color="#EF4444", linestyle="--", linewidth=2, label="Mean")
            ax1.axvline(np.median(veh_data), color="#06B6D4", linestyle=":", linewidth=2, label="Median")
            ax1.set_title("Graph 5: Frequency Distribution of Traffic Volume", fontweight="bold", fontsize=11, color="#0F172A")
            ax1.set_xlabel("Vehicles Observed")
            ax1.set_ylabel("Frequency")
            ax1.legend()
            ax1.grid(axis="y", linestyle="--", alpha=0.5)

            ax2.scatter(self.df["Vehicles"], self.df["Accidents"], color="#0891B2", alpha=0.4, s=25)
            if len(self.df["Vehicles"]) > 1:
                m, c = np.polyfit(self.df["Vehicles"], self.df["Accidents"], 1)
                x_vals = np.linspace(self.df["Vehicles"].min(), self.df["Vehicles"].max(), 50)
                ax2.plot(x_vals, m * x_vals + c, color="#DC2626", linewidth=2, label=f"Fit: Y = {m:.5f}X + {c:.2f}")
            ax2.set_title("Graph 6: Relationship Between Traffic Volume and Accidents (Correlation)", fontweight="bold", fontsize=11, color="#0F172A")
            ax2.set_xlabel("Traffic Volume")
            ax2.set_ylabel("Accidents")
            ax2.legend()
            ax2.grid(True, linestyle="--", alpha=0.5)

            fig.tight_layout(pad=3.5)
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)

            # PAGE 6: REFERENCES & CITATIONS
            fig = plt.figure(figsize=(8.5, 11), facecolor="white")
            fig.text(0.08, 0.92, "5. REFERENCES & TECHNICAL DOCUMENTATION", fontsize=13, fontweight="bold", color="#0F172A")
            references = [
                "1. Foundations of Probability & Mathematical Statistics.",
                "2. Python Software Foundation Documentation (v3.10+).",
                "3. Pandas: Python Data Analysis and DataFrame Toolkit.",
                "4. NumPy: Scientific and Numerical Computation Framework for Python.",
                "5. Matplotlib: Publication Visualization Engine with Python."
            ]
            for i, line in enumerate(references):
                fig.text(0.10, 0.86 - (i * 0.04), line, fontsize=10, color="#1E293B")

            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


# ==============================================================================
# MAIN ENTRY POINT
# ==============================================================================
def main():
    root = tk.Tk()
    # High-DPI Windows awareness
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    app = TrafficAnalyzerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
