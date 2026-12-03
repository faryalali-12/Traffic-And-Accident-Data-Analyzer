"""
Traffic & Accident Analyzer — Live Web Application (Streamlit Edition)
BSCS Probability & Statistics Project | Team Theeta
(Faryal Ali · Uzma Noureen · Manahil Eman)

Run locally:
    streamlit run streamlit_app.py

Deploy on Streamlit Community Cloud:
    Main file path: streamlit_app.py
"""

from __future__ import annotations

import io
import math
import os
import zipfile
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
import streamlit as st

from reportlab.lib import colors as rl_colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (
    HRFlowable,
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# ---------------------------------------------------------------------------
# Page Configuration & Custom Executive Theme CSS
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Traffic & Accident Analyzer — Probability & Statistics",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    /* Executive Dark Navy / Obsidian styling */
    .stApp {
        background-color: #0B1320;
        color: #E2E8F0;
    }

    section[data-testid="stSidebar"] {
        background-color: #0F1A2C;
        border-right: 1px solid #1E293B;
    }

    section[data-testid="stSidebar"] * {
        color: #E2E8F0;
    }

    .exec-banner {
        background: linear-gradient(135deg, #111F36 0%, #172B4D 100%);
        border: 1px solid #233858;
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 18px;
    }

    .exec-badges {
        display: flex;
        gap: 8px;
        margin-bottom: 8px;
        flex-wrap: wrap;
    }

    .badge-gold {
        background: rgba(242, 165, 65, 0.16);
        color: #F2A541;
        border: 1px solid rgba(242, 165, 65, 0.45);
        font-size: 11px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        letter-spacing: 0.5px;
    }

    .badge-cyan {
        background: rgba(19, 166, 160, 0.16);
        color: #2DD4BF;
        border: 1px solid rgba(19, 166, 160, 0.45);
        font-size: 11px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        letter-spacing: 0.5px;
    }

    .kpi-card {
        background: #111D32;
        border: 1px solid #1E3252;
        border-radius: 10px;
        padding: 14px 16px;
        height: 100%;
    }

    .kpi-accent-cyan { border-top: 3px solid #13A6A0; }
    .kpi-accent-gold { border-top: 3px solid #F2A541; }
    .kpi-accent-red { border-top: 3px solid #EF4444; }
    .kpi-accent-blue { border-top: 3px solid #3B82F6; }
    .kpi-accent-green { border-top: 3px solid #22C55E; }

    .kpi-label {
        font-size: 11px;
        font-weight: 700;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }

    .kpi-value {
        font-size: 26px;
        font-weight: 800;
        color: #F8FAFC;
        line-height: 1.15;
    }

    .kpi-sub {
        font-size: 12px;
        color: #64748B;
        margin-top: 4px;
    }

    .info-panel {
        background: #111D32;
        border: 1px solid #1E3252;
        border-radius: 10px;
        padding: 16px 18px;
        margin-bottom: 12px;
    }

    .formula-box {
        background: #0D1729;
        border: 1px solid #233858;
        border-left: 4px solid #13A6A0;
        border-radius: 8px;
        padding: 12px 16px;
        font-family: 'Consolas', 'Courier New', monospace;
        color: #2DD4BF;
        margin: 8px 0;
    }

    .callout-note {
        background: rgba(59, 130, 246, 0.12);
        border: 1px solid rgba(59, 130, 246, 0.35);
        border-radius: 8px;
        padding: 12px 15px;
        color: #BFDBFE;
        font-size: 13px;
        margin-top: 8px;
    }

    .callout-warn {
        background: rgba(242, 165, 65, 0.12);
        border: 1px solid rgba(242, 165, 65, 0.35);
        border-radius: 8px;
        padding: 12px 15px;
        color: #FDE68A;
        font-size: 13px;
        margin-top: 8px;
    }

    /* Streamlit Tabs styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background-color: #0F1A2C;
        padding: 6px;
        border-radius: 10px;
        border: 1px solid #1E293B;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px;
        color: #94A3B8;
        font-weight: 600;
        padding: 8px 14px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #1D3557 !important;
        color: #FFFFFF !important;
        border-bottom: 2px solid #13A6A0;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Color Constants for Matplotlib Charts (Dark Executive Theme)
# ---------------------------------------------------------------------------
CHART_BG = "#111D32"
CHART_AX_BG = "#0E182B"
CHART_TEXT = "#E2E8F0"
CHART_MUTED = "#94A3B8"
CHART_GRID = "#1E3252"
C_TEAL = "#13A6A0"
C_CYAN = "#2DD4BF"
C_GOLD = "#F2A541"
C_RED = "#EF4444"
C_BLUE = "#3B82F6"
C_GREEN = "#22C55E"
C_PURPLE = "#A855F7"


# ---------------------------------------------------------------------------
# Data Loading & Cleaning Engine
# ---------------------------------------------------------------------------
CANONICAL_COLUMNS = [
    "accident_label",
    "road",
    "road_condition",
    "weather",
    "light",
    "date",
    "day",
    "time",
    "hour",
    "peak_hour",
    "vehicles",
    "speed",
    "volume",
    "occupancy",
    "severity",
    "mile",
]

COLUMN_ALIASES: Dict[str, str] = {
    "incident at sensor (i)": "accident_label",
    "incident_at_sensor_(i)": "accident_label",
    "incident_at_sensor": "accident_label",
    "incident": "accident_label",
    "accident": "accident_label",
    "accident_label": "accident_label",
    "accidents": "accident_label",
    "target": "accident_label",
    "label": "accident_label",
    "is_accident": "accident_label",
    "crash": "accident_label",
    "road": "road",
    "road_id": "road",
    "road_code": "road",
    "route": "road",
    "highway": "road",
    "mile": "mile",
    "milepost": "mile",
    "mile_marker": "mile",
    "road_condition": "road_condition",
    "road condition": "road_condition",
    "surface": "road_condition",
    "road_surface": "road_condition",
    "date": "date",
    "incident_date": "date",
    "crash_date": "date",
    "day": "day",
    "day_of_week": "day",
    "hour": "hour",
    "incident_hour": "hour",
    "crash_hour": "hour",
    "time": "time",
    "incident_time": "time",
    "data_time": "time",
    "peak_hour": "peak_hour",
    "weather": "weather",
    "weather_condition": "weather",
    "light": "light",
    "lighting": "light",
    "light_condition": "light",
    "lighting_condition": "light",
    "severity": "severity",
    "type": "severity",
    "incident_type": "severity",
    "accident_type": "severity",
    "crash_severity": "severity",
    "vehicles": "vehicles",
    "vehicle_count": "vehicles",
    "num_vehicles": "vehicles",
    "speed (i)": "speed",
    "speed_(i)": "speed",
    "speed": "speed",
    "speed_mph": "speed",
    "volume (i)": "volume",
    "volume_(i)": "volume",
    "volume": "volume",
    "traffic_volume": "volume",
    "occupancy (i)": "occupancy",
    "occupancy_(i)": "occupancy",
    "occupancy": "occupancy",
    "lane_occupancy": "occupancy",
}

MISSING_TOKENS = {
    "", "--", "-", "---", "none", "nan", "null", "unknown", "n/a", "na", "?", "missing"
}


def normalize_column_name(col: str) -> str:
    cleaned = str(col).strip().lower()
    return COLUMN_ALIASES.get(cleaned, cleaned)


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        raise ValueError("The loaded dataset contains no records.")

    frame = df.copy()
    frame.rename(columns={c: normalize_column_name(c) for c in frame.columns}, inplace=True)
    frame = frame.loc[:, ~frame.columns.duplicated()].copy()

    if "accident_label" not in frame.columns:
        raise ValueError(
            "Dataset does not contain a recognizable accident label column "
            "(e.g., 'accident_label', 'incident at sensor (i)', or 'accidents')."
        )

    frame["accident_label"] = pd.to_numeric(frame["accident_label"], errors="coerce")
    frame = frame.dropna(subset=["accident_label"]).copy()
    # Keep binary 0/1 indicator (if count > 1 exists in some custom CSVs, preserve raw count in accident_count and binary flag in accident_label)
    if not frame["accident_label"].isin([0, 1]).all():
        frame["accident_count"] = frame["accident_label"].clip(lower=0)
        frame["accident_label"] = (frame["accident_label"] > 0).astype(int)
    else:
        frame["accident_label"] = frame["accident_label"].astype(int)

    if frame.empty:
        raise ValueError("No valid accident records found after cleaning.")

    for col in ["speed", "volume", "occupancy", "mile", "vehicles"]:
        if col not in frame.columns:
            frame[col] = np.nan
        else:
            frame[col] = pd.to_numeric(frame[col], errors="coerce")
            if col in ["speed", "volume", "occupancy", "vehicles"]:
                frame.loc[frame[col] < 0, col] = np.nan

    # Guard against corrupted extreme sensor glitches in vehicles/volume (> 1e9)
    if frame["vehicles"].notna().any():
        frame.loc[frame["vehicles"] > 1_000_000, "vehicles"] = np.nan

    if frame["vehicles"].isna().all() and frame["volume"].notna().any():
        frame["vehicles"] = (frame["volume"] * 35).round().astype("Int64")

    if "hour" not in frame.columns:
        frame["hour"] = np.nan
    else:
        hour_str = frame["hour"].astype(str).str.strip()
        extracted = hour_str.str.extract(r"^(\d{1,2})", expand=False)
        hour_num = pd.to_numeric(extracted, errors="coerce")
        frame["hour"] = hour_num.where(hour_num.between(0, 23), np.nan)

    if frame["hour"].isna().all() and "time" in frame.columns and frame["time"].notna().any():
        time_ext = frame["time"].astype(str).str.extract(r"^(\d{1,2})", expand=False)
        t_num = pd.to_numeric(time_ext, errors="coerce")
        frame["hour"] = t_num.where(t_num.between(0, 23), np.nan)

    if "peak_hour" not in frame.columns or frame["peak_hour"].isna().all():
        frame["peak_hour"] = frame["hour"].apply(
            lambda h: "Peak Hour" if pd.notna(h) and ((7 <= int(h) <= 10) or (16 <= int(h) <= 19)) else "Off-Peak"
        )

    for col in ["road", "road_condition", "date", "day", "time", "weather", "light", "severity"]:
        if col not in frame.columns:
            frame[col] = pd.NA
        else:
            s = frame[col].astype("string").str.strip()
            mask = s.str.lower().isin(MISSING_TOKENS) | (s == "")
            s = s.mask(mask, pd.NA)
            if col in ["weather", "light", "road_condition"]:
                s = s.str.title()
            elif col == "road":
                s = s.str.upper()
            frame[col] = s

    if (frame["day"].isna().all() or (frame["day"] == "").all()) and frame["date"].notna().any():
        try:
            dt = pd.to_datetime(frame["date"], errors="coerce")
            frame["day"] = dt.dt.day_name().astype("string")
        except Exception:
            pass

    if frame["road_condition"].isna().all():
        def infer_rc(w):
            if pd.isna(w):
                return "Dry"
            wl = str(w).lower()
            if any(x in wl for x in ["rain", "wet", "snow", "storm"]):
                return "Wet"
            if "ice" in wl or "freeze" in wl:
                return "Icy"
            return "Dry"
        frame["road_condition"] = frame["weather"].apply(infer_rc).astype("string")

    ordered = [c for c in CANONICAL_COLUMNS if c in frame.columns]
    remaining = [c for c in frame.columns if c not in ordered]
    return frame[ordered + remaining].reset_index(drop=True)


def load_csv_bytes(raw_bytes: bytes) -> pd.DataFrame:
    try:
        df = pd.read_csv(io.BytesIO(raw_bytes), low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(io.BytesIO(raw_bytes), encoding="latin1", low_memory=False)
    return clean_dataframe(df)


def load_zip_bytes(raw_bytes: bytes) -> pd.DataFrame:
    frames: List[pd.DataFrame] = []
    with zipfile.ZipFile(io.BytesIO(raw_bytes), "r") as archive:
        csv_names = [
            n for n in archive.namelist()
            if n.lower().endswith(".csv") and not n.startswith("__MACOSX")
        ]
        if not csv_names:
            raise ValueError("No CSV files found in the uploaded ZIP archive.")

        for name in csv_names:
            parts = [p.lower() for p in name.lower().replace("\\", "/").split("/")[:-1]]
            inferred_label: Optional[int] = None
            for p in parts:
                if any(x in p for x in ["non-accident", "non accident", "non_accident", "nonaccidental", "non accidental"]):
                    inferred_label = 0
                    break
                elif any(x in p for x in ["accident", "accidental", "crash"]):
                    inferred_label = 1
                    break

            try:
                with archive.open(name) as f:
                    data = f.read()
                try:
                    part = pd.read_csv(io.BytesIO(data), low_memory=False)
                except UnicodeDecodeError:
                    part = pd.read_csv(io.BytesIO(data), encoding="latin1", low_memory=False)
                if not part.empty:
                    norm_cols = [normalize_column_name(c) for c in part.columns]
                    if "accident_label" not in norm_cols and inferred_label is not None:
                        part["accident_label"] = inferred_label
                    frames.append(part)
            except Exception:
                continue

    if not frames:
        raise ValueError("Could not extract any usable CSV records from the ZIP archive.")
    return clean_dataframe(pd.concat(frames, ignore_index=True, sort=False))


@st.cache_data(show_spinner=False)
def load_default_dataset() -> Tuple[Optional[pd.DataFrame], str]:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        ("sample_traffic_data.csv", "csv"),
        ("traffic_accident_cleaned.csv", "csv"),
        ("Traffic Acident.zip", "zip"),
    ]
    for fname, kind in candidates:
        fpath = os.path.join(base_dir, fname)
        if os.path.exists(fpath):
            with open(fpath, "rb") as f:
                raw = f.read()
            df = load_csv_bytes(raw) if kind == "csv" else load_zip_bytes(raw)
            return df, fname
    return None, "None"


# ---------------------------------------------------------------------------
# Statistical & Probability Calculation Functions
# ---------------------------------------------------------------------------
def compute_series_stats(series: pd.Series) -> Dict[str, float]:
    clean = pd.to_numeric(series, errors="coerce").dropna().astype(float)
    n = len(clean)
    if n == 0:
        return {k: np.nan for k in ["count", "mean", "median", "mode", "min", "max", "range", "variance", "std", "q1", "q3", "iqr", "skewness", "sum"]}
    mode_s = clean.mode()
    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    return {
        "count": n,
        "mean": float(clean.mean()),
        "median": float(clean.median()),
        "mode": float(mode_s.iloc[0]) if not mode_s.empty else np.nan,
        "min": float(clean.min()),
        "max": float(clean.max()),
        "range": float(clean.max() - clean.min()),
        "variance": float(clean.var(ddof=1)) if n > 1 else 0.0,
        "std": float(clean.std(ddof=1)) if n > 1 else 0.0,
        "q1": q1,
        "q3": q3,
        "iqr": q3 - q1,
        "skewness": float(clean.skew()) if n > 2 else 0.0,
        "sum": float(clean.sum()),
    }


def compute_comparative_stats_df(df: pd.DataFrame, variable: str) -> pd.DataFrame:
    if variable not in df.columns or df[variable].dropna().empty:
        return pd.DataFrame()
    s_all = compute_series_stats(df[variable])
    s_acc = compute_series_stats(df.loc[df["accident_label"] == 1, variable])
    s_non = compute_series_stats(df.loc[df["accident_label"] == 0, variable])

    rows = [
        ("Observations (n)", "count", "{:,.0f}"),
        ("Mean (X̄ = ΣX / n)", "mean", "{:,.2f}"),
        ("Median (Middle Value)", "median", "{:,.2f}"),
        ("Mode (Most Frequent)", "mode", "{:,.2f}"),
        ("Standard Deviation (s)", "std", "{:,.2f}"),
        ("Sample Variance (s²)", "variance", "{:,.2f}"),
        ("Minimum Value", "min", "{:,.2f}"),
        ("Maximum Value", "max", "{:,.2f}"),
        ("Range (Max − Min)", "range", "{:,.2f}"),
        ("First Quartile (Q₁ - 25%)", "q1", "{:,.2f}"),
        ("Third Quartile (Q₃ - 75%)", "q3", "{:,.2f}"),
        ("Interquartile Range (IQR)", "iqr", "{:,.2f}"),
        ("Total Sum (ΣX)", "sum", "{:,.2f}"),
    ]

    def fmt(val: float, fstr: str) -> str:
        return "N/A" if pd.isna(val) or np.isnan(val) else fstr.format(val)

    return pd.DataFrame([
        {
            "Statistical Measure": label,
            "Overall Sample": fmt(s_all[key], fstr),
            "Accident Cases (y=1)": fmt(s_acc[key], fstr),
            "Non-Accident Cases (y=0)": fmt(s_non[key], fstr),
        }
        for label, key, fstr in rows
    ])


def conditional_prob_table(df: pd.DataFrame, col: str) -> pd.DataFrame:
    if col not in df.columns:
        return pd.DataFrame()
    valid = df.dropna(subset=[col]).copy()
    if valid.empty:
        return pd.DataFrame()
    total_acc = int(df["accident_label"].sum())
    grp = valid.groupby(col, dropna=True)["accident_label"].agg(
        Accidents="sum", Observations="count"
    ).reset_index()
    grp["Non-Accidents"] = grp["Observations"] - grp["Accidents"]
    grp["P(Accident | Category) %"] = grp["Accidents"] / grp["Observations"] * 100.0
    grp["P(Category | Accident) %"] = (grp["Accidents"] / total_acc * 100.0) if total_acc > 0 else 0.0
    grp["Reliability"] = grp["Observations"].apply(
        lambda n: "Limited (n<20)" if n < 20 else ("Moderate (n<50)" if n < 50 else "Robust (n≥50)")
    )
    grp.rename(columns={col: "Category"}, inplace=True)
    return grp.sort_values("P(Accident | Category) %", ascending=False).reset_index(drop=True)


def calculate_multi_variable_probability(
    df: pd.DataFrame,
    weather: str,
    road_condition: str,
    light: str,
    peak_hour: str,
    speed_range: str,
    traffic_level: str,
) -> Dict[str, Any]:
    total_n = len(df)
    total_acc = int(df["accident_label"].sum()) if total_n > 0 else 0
    baseline_pct = (total_acc / total_n * 100.0) if total_n > 0 else 0.0

    subset = df.copy()
    conds: List[str] = []

    if weather != "All / Any":
        subset = subset[subset["weather"].astype(str).str.lower() == weather.lower()]
        conds.append(f"Weather = {weather}")
    if road_condition != "All / Any":
        subset = subset[subset["road_condition"].astype(str).str.lower() == road_condition.lower()]
        conds.append(f"Road = {road_condition}")
    if light != "All / Any":
        subset = subset[subset["light"].astype(str).str.lower() == light.lower()]
        conds.append(f"Light = {light}")
    if peak_hour != "All / Any":
        subset = subset[subset["peak_hour"].astype(str).str.lower() == peak_hour.lower()]
        conds.append(f"Time = {peak_hour}")
    if speed_range != "All / Any" and "speed" in subset.columns:
        if "Low" in speed_range:
            subset = subset[subset["speed"] < 45]
        elif "Normal" in speed_range:
            subset = subset[subset["speed"].between(45, 65)]
        elif "High" in speed_range:
            subset = subset[subset["speed"] > 65]
        conds.append(f"Speed = {speed_range}")
    if traffic_level != "All / Any":
        col_use = "volume" if "volume" in subset.columns and subset["volume"].notna().any() else "vehicles"
        if col_use in subset.columns and df[col_use].notna().any():
            med = float(df[col_use].median())
            if "High" in traffic_level:
                subset = subset[subset[col_use] >= med * 1.2]
            elif "Low" in traffic_level:
                subset = subset[subset[col_use] < med * 0.8]
            elif "Medium" in traffic_level:
                subset = subset[subset[col_use].between(med * 0.8, med * 1.2)]
            conds.append(f"Traffic = {traffic_level}")

    n_match = len(subset)
    acc_match = int(subset["accident_label"].sum()) if n_match > 0 else 0
    non_match = n_match - acc_match
    prob_pct = (acc_match / n_match * 100.0) if n_match > 0 else 0.0
    delta = prob_pct - baseline_pct if n_match > 0 else 0.0
    rel_risk = (prob_pct / baseline_pct) if (baseline_pct > 0 and n_match > 0) else 1.0

    if n_match == 0:
        risk_lbl, risk_col = "No Matching Data", "#94A3B8"
    elif prob_pct < 25:
        risk_lbl, risk_col = "Low Empirical Risk", "#22C55E"
    elif prob_pct < 50:
        risk_lbl, risk_col = "Moderate Risk", "#3B82F6"
    elif prob_pct < 70:
        risk_lbl, risk_col = "Elevated Risk", "#F2A541"
    else:
        risk_lbl, risk_col = "High Empirical Risk", "#EF4444"

    cond_str = ", ".join(conds) if conds else "All Observations"
    formula = (
        f"P(Accident | {cond_str}) = {acc_match:,} / {n_match:,} = {prob_pct:.2f}%"
        if n_match > 0
        else f"P(Accident | {cond_str}) = 0 / 0 (Undefined — no matching observations)"
    )

    if n_match == 0:
        reliability = "No sample observations match this exact filter combination."
        explanation = "No matching observations exist in the dataset for this combination. Try setting one or more filters to 'All / Any'."
    else:
        reliability = (
            f"Limited evidence (n = {n_match}) — interpret cautiously."
            if n_match < 20
            else f"Moderate sample (n = {n_match})." if n_match < 50 else f"Robust sample size (n = {n_match} observations)."
        )
        direction = "higher than" if delta > 0 else ("lower than" if delta < 0 else "equal to")
        explanation = (
            f"Among the {n_match:,} historical observations matching ({cond_str}), {acc_match:,} were accidents ({prob_pct:.2f}%). "
            f"This is {abs(delta):.2f} percentage points {direction} the dataset baseline ({baseline_pct:.2f}%)."
        )

    return {
        "n_matching": n_match,
        "accidents_matching": acc_match,
        "non_accidents_matching": non_match,
        "probability_pct": prob_pct,
        "baseline_pct": baseline_pct,
        "delta": delta,
        "relative_risk": rel_risk,
        "risk_label": risk_lbl,
        "risk_color": risk_col,
        "reliability": reliability,
        "formula": formula,
        "explanation": explanation,
    }


def generate_insights(df: pd.DataFrame) -> List[Dict[str, str]]:
    insights: List[Dict[str, str]] = []
    if df.empty:
        return insights
    total_n = len(df)
    total_acc = int(df["accident_label"].sum())
    baseline = total_acc / total_n * 100.0 if total_n > 0 else 0.0

    # Peak Hour
    vh = df.dropna(subset=["hour"])
    if not vh.empty:
        hg = vh.groupby("hour")["accident_label"].agg(obs="count", acc="sum")
        hg["rate"] = hg["acc"] / hg["obs"] * 100.0
        elig = hg[hg["obs"] >= max(3, int(total_n * 0.02))]
        if not elig.empty:
            ph = int(elig["rate"].idxmax())
            pr = float(elig.loc[ph, "rate"])
            pa = int(elig.loc[ph, "acc"])
            po = int(elig.loc[ph, "obs"])
            insights.append({
                "category": "Temporal Pattern",
                "title": f"Highest Observed Accident Proportion at Hour {ph:02d}:00",
                "finding": f"During {ph:02d}:00–{ph:02d}:59, {pa:,} of {po:,} observations were accidents ({pr:.2f}%), vs. {baseline:.2f}% baseline.",
                "recommendation": f"Prioritize traffic monitoring, speed advisories, and visibility checks around {ph:02d}:00.",
            })

    # Lighting
    vl = df.dropna(subset=["light"])
    if not vl.empty:
        lg = vl.groupby("light")["accident_label"].agg(obs="count", acc="sum")
        lg["rate"] = lg["acc"] / lg["obs"] * 100.0
        for name, row in lg.sort_values("rate", ascending=False).iterrows():
            if row["obs"] >= 10:
                insights.append({
                    "category": "Lighting Condition",
                    "title": f"Lighting Profile: '{name}'",
                    "finding": f"Under '{name}' lighting, {int(row['acc']):,} of {int(row['obs']):,} records were accidents ({row['rate']:.2f}%).",
                    "recommendation": "Evaluate street illumination, lane reflectors, and nighttime warning signage on high-incidence corridors.",
                })
                break

    # Weather
    vw = df.dropna(subset=["weather"])
    if not vw.empty:
        wg = vw.groupby("weather")["accident_label"].agg(obs="count", acc="sum")
        wg["rate"] = wg["acc"] / wg["obs"] * 100.0
        for name, row in wg.sort_values("rate", ascending=False).iterrows():
            if row["obs"] >= 5:
                insights.append({
                    "category": "Weather Association",
                    "title": f"Weather Condition: '{name}'",
                    "finding": f"Observations under '{name}' weather show an observed accident rate of {row['rate']:.2f}% ({int(row['acc']):,}/{int(row['obs']):,}). Association does not imply sole causation.",
                    "recommendation": "Use weather-responsive speed advisories and verify drainage/skid resistance during adverse weather.",
                })
                break

    # Road Code Hotspot
    vr = df.dropna(subset=["road"])
    if not vr.empty:
        rg = vr.groupby("road")["accident_label"].agg(obs="count", acc="sum")
        rg["rate"] = rg["acc"] / rg["obs"] * 100.0
        er = rg[rg["obs"] >= 10].sort_values("acc", ascending=False)
        if not er.empty:
            top_r = str(er.index[0])
            insights.append({
                "category": "Road Corridor Code",
                "title": f"Corridor '{top_r}' Accounts for Highest Accident Volume",
                "finding": f"Road identifier '{top_r}' recorded {int(er.loc[top_r, 'acc']):,} accidents across {int(er.loc[top_r, 'obs']):,} observations ({er.loc[top_r, 'rate']:.2f}%).",
                "recommendation": f"Conduct corridor safety engineering audit on sensor segment '{top_r}' (speed calming and congestion review).",
            })

    return insights


# ---------------------------------------------------------------------------
# Matplotlib Dark Executive Theme Helper & 6 Dedicated Chart Builders
# ---------------------------------------------------------------------------
def style_dark_ax(ax: plt.Axes, grid_axis: str = "y") -> None:
    ax.set_facecolor(CHART_AX_BG)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(CHART_GRID)
    ax.spines["bottom"].set_color(CHART_GRID)
    ax.tick_params(colors=CHART_MUTED, labelsize=8.5)
    if grid_axis in ("y", "both"):
        ax.grid(axis="y", color=CHART_GRID, linestyle="--", linewidth=0.7, alpha=0.7)
    if grid_axis in ("x", "both"):
        ax.grid(axis="x", color=CHART_GRID, linestyle="--", linewidth=0.7, alpha=0.7)
    if grid_axis == "y":
        ax.grid(axis="x", visible=False)
    elif grid_axis == "x":
        ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)


def fig_hourly_traffic(df: pd.DataFrame) -> Figure:
    fig = Figure(figsize=(9.5, 4.3), dpi=110, facecolor=CHART_BG)
    ax1 = fig.add_subplot(111)
    style_dark_ax(ax1, "y")

    vh = df.dropna(subset=["hour"])
    if vh.empty:
        ax1.text(0.5, 0.5, "No hourly timestamps available", ha="center", va="center", color=CHART_MUTED, transform=ax1.transAxes)
        return fig

    vol_col = "volume" if "volume" in vh.columns and vh["volume"].notna().any() else "vehicles"
    grp = vh.groupby("hour").agg(
        acc=("accident_label", "sum"),
        obs=("accident_label", "count"),
        avg_vol=(vol_col, "mean") if vol_col in vh.columns else ("accident_label", "count"),
    ).reindex(range(24))
    grp["rate"] = (grp["acc"] / grp["obs"] * 100.0).fillna(0)
    grp["avg_vol"] = grp["avg_vol"].fillna(0)

    x = grp.index.to_numpy(dtype=int)
    y_vol = grp["avg_vol"].to_numpy()
    y_rate = grp["rate"].to_numpy()

    l1 = ax1.plot(x, y_vol, color=C_CYAN, linewidth=2.4, marker="o", markersize=4.5, label=f"Average {vol_col.capitalize()}")
    ax1.fill_between(x, y_vol, color=C_CYAN, alpha=0.14)
    ax1.set_ylabel(f"Average {vol_col.capitalize()}", color=C_CYAN, fontsize=9, fontweight="bold")
    ax1.set_xlabel("Hour of Day (00:00 – 23:00)", color=CHART_MUTED, fontsize=9)
    ax1.set_xlim(-0.5, 23.5)
    ax1.set_xticks(range(0, 24, 2))
    ax1.set_xticklabels([f"{h:02d}:00" for h in range(0, 24, 2)])

    ax2 = ax1.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_color(CHART_GRID)
    ax2.grid(visible=False)
    l2 = ax2.plot(x, y_rate, color=C_GOLD, linewidth=2.0, linestyle="--", marker="s", markersize=3.5, label="Accident Rate (%)")
    ax2.set_ylabel("Observed Accident Rate (%)", color=C_GOLD, fontsize=9, fontweight="bold")
    ax2.tick_params(colors=C_GOLD, labelsize=8.5)

    lines = l1 + l2
    ax1.legend(lines, [l.get_label() for l in lines], loc="upper left", facecolor=CHART_BG, edgecolor=CHART_GRID, labelcolor=CHART_TEXT, fontsize=8.5)
    ax1.set_title("24-Hour Traffic Volume & Accident Rate Curve", color=CHART_TEXT, fontsize=11, fontweight="bold", loc="left", pad=10)
    fig.tight_layout()
    return fig


def fig_accidents_by_day(df: pd.DataFrame) -> Figure:
    fig = Figure(figsize=(9.5, 4.3), dpi=110, facecolor=CHART_BG)
    ax = fig.add_subplot(111)
    style_dark_ax(ax, "y")

    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    vd = df.dropna(subset=["day"])
    if vd.empty:
        ax.text(0.5, 0.5, "No weekday data available", ha="center", va="center", color=CHART_MUTED, transform=ax.transAxes)
        return fig

    grp = vd.groupby("day")["accident_label"].agg(acc="sum", obs="count").reindex(day_order).dropna(how="all").fillna(0)
    bars = ax.bar(grp.index, grp["acc"], color=C_BLUE, width=0.55, alpha=0.9)
    for bar, acc_c, obs_c in zip(bars, grp["acc"], grp["obs"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5, f"{int(acc_c)}\n(n={int(obs_c)})", ha="center", va="bottom", color=CHART_TEXT, fontsize=8, fontweight="bold")
    ax.set_title("Recorded Accidents by Day of the Week", color=CHART_TEXT, fontsize=11, fontweight="bold", loc="left", pad=10)
    ax.set_ylabel("Accident Count", color=CHART_MUTED, fontsize=9)
    fig.tight_layout()
    return fig


def fig_weather_and_road(df: pd.DataFrame) -> Figure:
    fig = Figure(figsize=(9.5, 4.3), dpi=110, facecolor=CHART_BG)
    ax1 = fig.add_subplot(121)
    ax2 = fig.add_subplot(122)
    style_dark_ax(ax1, "x")
    style_dark_ax(ax2, "x")

    vw = df.dropna(subset=["weather"])
    if not vw.empty:
        wg = vw.groupby("weather")["accident_label"].agg(obs="count", acc="sum")
        wg["rate"] = wg["acc"] / wg["obs"] * 100.0
        wg = wg.sort_values("rate", ascending=True)
        b1 = ax1.barh(wg.index.astype(str), wg["rate"], color=C_TEAL, height=0.52)
        for bar, r, n in zip(b1, wg["rate"], wg["obs"]):
            ax1.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height() / 2, f"{r:.1f}% (n={n})", va="center", color=CHART_TEXT, fontsize=8, fontweight="bold")
        ax1.set_xlim(0, max(wg["rate"].max() * 1.28, 10))
    ax1.set_title("P(Accident | Weather Condition)", color=CHART_TEXT, fontsize=10, fontweight="bold", loc="left")
    ax1.set_xlabel("Observed Accident Rate (%)", color=CHART_MUTED, fontsize=8.5)

    vr = df.dropna(subset=["road_condition"])
    if not vr.empty:
        rg = vr.groupby("road_condition")["accident_label"].agg(obs="count", acc="sum")
        rg["rate"] = rg["acc"] / rg["obs"] * 100.0
        rg = rg.sort_values("rate", ascending=True)
        cols = [C_GREEN if "dry" in str(x).lower() else C_RED for x in rg.index]
        b2 = ax2.barh(rg.index.astype(str), rg["rate"], color=cols, height=0.45)
        for bar, r, n in zip(b2, rg["rate"], rg["obs"]):
            ax2.text(bar.get_width() + 1.2, bar.get_y() + bar.get_height() / 2, f"{r:.1f}% (n={n})", va="center", color=CHART_TEXT, fontsize=8, fontweight="bold")
        ax2.set_xlim(0, max(rg["rate"].max() * 1.28, 10))
    ax2.set_title("P(Accident | Road Surface)", color=CHART_TEXT, fontsize=10, fontweight="bold", loc="left")
    ax2.set_xlabel("Observed Accident Rate (%)", color=CHART_MUTED, fontsize=8.5)

    fig.tight_layout(pad=2.2)
    return fig


def fig_severity_donut(df: pd.DataFrame) -> Figure:
    fig = Figure(figsize=(8.0, 4.3), dpi=110, facecolor=CHART_BG)
    ax = fig.add_subplot(111)
    ax.set_facecolor(CHART_BG)

    acc_df = df[df["accident_label"] == 1]
    vs = acc_df["severity"].dropna()
    vs = vs[~vs.astype(str).str.lower().isin(["none", "", "--"])]

    if vs.empty:
        ax.text(0.5, 0.5, "No severity categories recorded", ha="center", va="center", color=CHART_MUTED, transform=ax.transAxes)
        return fig

    counts = vs.value_counts()
    palette = [C_TEAL, C_GOLD, C_RED, C_BLUE, C_PURPLE]
    ax.pie(
        counts.values,
        labels=[f"{k}\n({v:,})" for k, v in counts.items()],
        autopct="%1.1f%%",
        startangle=140,
        colors=palette[: len(counts)],
        wedgeprops=dict(width=0.45, edgecolor=CHART_BG, linewidth=2.5),
        textprops=dict(fontsize=9, color=CHART_TEXT, fontweight="bold"),
        pctdistance=0.75,
    )
    ax.set_title("Accident Severity Share Breakdown", color=CHART_TEXT, fontsize=11, fontweight="bold", pad=10)
    fig.tight_layout()
    return fig


def fig_traffic_histogram(df: pd.DataFrame, feature: str = "speed") -> Figure:
    fig = Figure(figsize=(9.5, 4.3), dpi=110, facecolor=CHART_BG)
    ax1 = fig.add_subplot(121)
    ax2 = fig.add_subplot(122)
    style_dark_ax(ax1, "y")
    style_dark_ax(ax2, "y")

    clean = df.dropna(subset=[feature])
    if clean.empty:
        ax1.text(0.5, 0.5, f"No valid {feature} data", ha="center", va="center", color=CHART_MUTED, transform=ax1.transAxes)
        return fig

    vals = clean[feature].astype(float).values
    ax1.hist(vals, bins=min(20, max(6, clean[feature].nunique())), density=True, color=C_TEAL, alpha=0.65, edgecolor=CHART_BG, label="Empirical Frequency")

    # Fitted Normal Curve: N(mu, sigma)
    mu = float(np.mean(vals))
    sigma = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
    if sigma > 0:
        xs = np.linspace(vals.min(), vals.max(), 200)
        pdf = (1.0 / (sigma * np.sqrt(2.0 * np.pi))) * np.exp(-0.5 * ((xs - mu) / sigma) ** 2)
        ax1.plot(xs, pdf, color=C_GOLD, linewidth=2.2, label=f"Normal Fit (μ={mu:.1f}, σ={sigma:.1f})")

    ax1.set_title(f"{feature.capitalize()} Distribution & Normal Curve", color=CHART_TEXT, fontsize=10, fontweight="bold", loc="left")
    ax1.set_xlabel(feature.capitalize(), color=CHART_MUTED, fontsize=8.5)
    ax1.set_ylabel("Density", color=CHART_MUTED, fontsize=8.5)
    ax1.legend(facecolor=CHART_BG, edgecolor=CHART_GRID, labelcolor=CHART_TEXT, fontsize=8)

    # Box plot Accident vs Non-Accident
    acc_v = clean.loc[clean["accident_label"] == 1, feature].values
    non_v = clean.loc[clean["accident_label"] == 0, feature].values
    plot_data = [non_v if len(non_v) > 0 else [0], acc_v if len(acc_v) > 0 else [0]]
    try:
        bp = ax2.boxplot(plot_data, tick_labels=["Non-Accident (0)", "Accident (1)"], patch_artist=True, widths=0.45)
    except TypeError:
        bp = ax2.boxplot(plot_data, labels=["Non-Accident (0)", "Accident (1)"], patch_artist=True, widths=0.45)

    for patch, c in zip(bp["boxes"], [C_TEAL, C_RED]):
        patch.set_facecolor(c)
        patch.set_alpha(0.55)
        patch.set_edgecolor(CHART_TEXT)
    for elem in ["whiskers", "caps"]:
        for item in bp[elem]:
            item.set_color(CHART_MUTED)
    for med in bp["medians"]:
        med.set_color(C_GOLD)
        med.set_linewidth(2.0)

    ax2.set_title(f"Box Plot: {feature.capitalize()} by Outcome", color=CHART_TEXT, fontsize=10, fontweight="bold", loc="left")
    ax2.set_ylabel(feature.capitalize(), color=CHART_MUTED, fontsize=8.5)
    fig.tight_layout(pad=2.2)
    return fig


def fig_correlation_scatter(df: pd.DataFrame, x_col: str = "volume") -> Tuple[Figure, Dict[str, float]]:
    fig = Figure(figsize=(9.5, 4.3), dpi=110, facecolor=CHART_BG)
    ax = fig.add_subplot(111)
    style_dark_ax(ax, "both")

    metrics = {"r": np.nan, "slope": np.nan, "intercept": np.nan, "n_bins": 0}
    valid = df.dropna(subset=[x_col]).copy()
    if valid.empty or valid[x_col].nunique() < 2:
        ax.text(0.5, 0.5, f"Insufficient {x_col} variation for correlation analysis", ha="center", va="center", color=CHART_MUTED, transform=ax.transAxes)
        return fig, metrics

    # Group by unique x or bins to compute empirical accident rate / count vs volume/speed
    if valid[x_col].nunique() > 25:
        valid["_bin"] = pd.qcut(valid[x_col], q=min(20, valid[x_col].nunique()), duplicates="drop")
        grouped = valid.groupby("_bin", observed=True).agg(
            x_mean=(x_col, "mean"),
            acc_rate=("accident_label", lambda s: s.mean() * 100.0),
            obs=("accident_label", "count"),
        ).dropna()
    else:
        grouped = valid.groupby(x_col).agg(
            x_mean=(x_col, "mean"),
            acc_rate=("accident_label", lambda s: s.mean() * 100.0),
            obs=("accident_label", "count"),
        ).reset_index(drop=True)

    if len(grouped) < 2:
        ax.text(0.5, 0.5, "Insufficient grouped bins for regression line", ha="center", va="center", color=CHART_MUTED, transform=ax.transAxes)
        return fig, metrics

    x = grouped["x_mean"].to_numpy(dtype=float)
    y = grouped["acc_rate"].to_numpy(dtype=float)
    sizes = np.clip(grouped["obs"].to_numpy(dtype=float) * 6, 40, 280)

    r = float(np.corrcoef(x, y)[0, 1]) if np.std(x) > 0 and np.std(y) > 0 else 0.0
    slope, intercept = np.polyfit(x, y, 1)
    metrics = {"r": r, "slope": float(slope), "intercept": float(intercept), "n_bins": len(grouped)}

    ax.scatter(x, y, s=sizes, color=C_CYAN, alpha=0.8, edgecolors="white", linewidth=0.9, label="Grouped Observations")
    xs = np.linspace(x.min(), x.max(), 100)
    ax.plot(xs, slope * xs + intercept, color=C_GOLD, linewidth=2.2, label=f"Regression: Y = {slope:.3f}X + {intercept:.2f} (r = {r:.3f})")

    ax.set_title(f"{x_col.capitalize()} vs. Accident Rate (%) — Linear Regression & Pearson r", color=CHART_TEXT, fontsize=10.5, fontweight="bold", loc="left", pad=10)
    ax.set_xlabel(f"{x_col.capitalize()} (Binned Mean)", color=CHART_MUTED, fontsize=9)
    ax.set_ylabel("Observed Accident Rate (%)", color=CHART_MUTED, fontsize=9)
    ax.legend(facecolor=CHART_BG, edgecolor=CHART_GRID, labelcolor=CHART_TEXT, fontsize=8.5)
    fig.tight_layout()
    return fig, metrics


# ---------------------------------------------------------------------------
# PDF Academic Report Builder (In-Memory BytesIO for st.download_button)
# ---------------------------------------------------------------------------
class NumberedPDFCanvas(rl_canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_decorations(self, page_count: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(rl_colors.HexColor("#718096"))
        if self._pageNumber > 1:
            self.drawString(54, 750, "Traffic & Accident Analyzer — Probability & Statistics Report")
            self.line(54, 745, 558, 745)
        self.line(54, 45, 558, 45)
        self.drawString(54, 32, "Team Theeta (Faryal Ali, Uzma Noureen, Manahil Eman) | BSCS Probability & Statistics")
        self.drawRightString(558, 32, f"Page {self._pageNumber} of {page_count}")
        self.restoreState()


def build_pdf_bytes(df: pd.DataFrame, source_name: str) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter, leftMargin=54, rightMargin=54, topMargin=54, bottomMargin=54)
    c_prim = rl_colors.HexColor("#1D3557")
    c_teal = rl_colors.HexColor("#13A6A0")
    c_bg = rl_colors.HexColor("#F4F7FB")
    c_border = rl_colors.HexColor("#CBD5E1")

    title_st = ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=c_prim, spaceAfter=4)
    sub_st = ParagraphStyle("S", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=c_teal, spaceAfter=10)
    h1_st = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=c_prim, spaceBefore=12, spaceAfter=6)
    body_st = ParagraphStyle("B", fontName="Helvetica", fontSize=8.5, leading=12, textColor=rl_colors.HexColor("#14243A"), spaceAfter=5)

    elements: List[Any] = [
        Paragraph("TRAFFIC & ACCIDENT ANALYZER", title_st),
        Paragraph("Empirical Statistical Analysis & Probability Report — Team Theeta", sub_st),
        HRFlowable(width="100%", thickness=1.5, color=c_teal, spaceAfter=10),
    ]

    total_n = len(df)
    total_acc = int(df["accident_label"].sum()) if total_n > 0 else 0
    rate = (total_acc / total_n * 100.0) if total_n > 0 else 0.0

    meta_tbl = Table(
        [
            [Paragraph("<b>Team:</b> Theeta (Faryal Ali, Uzma Noureen, Manahil Eman)", body_st), Paragraph(f"<b>Total Observations (N):</b> {total_n:,}", body_st)],
            [Paragraph("<b>Course:</b> BSCS Probability & Statistics", body_st), Paragraph(f"<b>Accident Records:</b> {total_acc:,} ({rate:.2f}%)", body_st)],
            [Paragraph("<b>Submitted To:</b> Ma'am Hira Shehzadi", body_st), Paragraph(f"<b>Dataset Source:</b> {source_name}", body_st)],
        ],
        colWidths=[270, 234],
    )
    meta_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), c_bg),
        ("BOX", (0, 0), (-1, -1), 0.5, c_border),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, c_border),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.extend([meta_tbl, Spacer(1, 10)])

    elements.append(Paragraph("1. Descriptive Statistics Summary", h1_st))
    speed_df = compute_comparative_stats_df(df, "speed" if "speed" in df.columns and df["speed"].notna().any() else "volume")
    if not speed_df.empty:
        rows = [list(speed_df.columns)] + speed_df.values.tolist()
        t = Table(rows, colWidths=[150, 118, 118, 118])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), c_prim),
            ("TEXTCOLOR", (0, 0), (-1, 0), rl_colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [rl_colors.white, c_bg]),
            ("GRID", (0, 0), (-1, -1), 0.5, c_border),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.extend([t, Spacer(1, 10)])

    # Save 1 clean composite chart image in memory
    fig = Figure(figsize=(7.2, 2.8), dpi=180, facecolor="white")
    ax1 = fig.add_subplot(121)
    ax2 = fig.add_subplot(122)
    ax1.pie([total_acc, total_n - total_acc], labels=["Accidents", "Non-Accidents"], autopct="%1.1f%%", colors=["#D9534F", "#13A6A0"], wedgeprops=dict(width=0.45, edgecolor="white"))
    ax1.set_title("Accident vs Non-Accident Split", fontsize=9, fontweight="bold", color="#1D3557")
    wt = conditional_prob_table(df, "weather")
    if not wt.empty:
        wt_s = wt.head(5).sort_values("P(Accident | Category) %")
        bars = ax2.barh(wt_s["Category"].astype(str), wt_s["P(Accident | Category) %"], color="#13A6A0", height=0.5)
        ax2.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=7)
    ax2.set_title("Accident Rate by Weather (%)", fontsize=9, fontweight="bold", color="#1D3557")
    fig.tight_layout()
    img_buf = io.BytesIO()
    fig.savefig(img_buf, format="png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    img_buf.seek(0)

    elements.append(Paragraph("2. Graphical Summary", h1_st))
    elements.append(RLImage(img_buf, width=500, height=195))
    elements.append(Spacer(1, 10))

    elements.append(Paragraph("3. Key Evidence-Based Insights", h1_st))
    for ins in generate_insights(df):
        elements.append(Paragraph(f"<b>• {ins['category']} — {ins['title']}:</b> {ins['finding']} <i>Action: {ins['recommendation']}</i>", body_st))

    elements.append(Spacer(1, 8))
    elements.append(Paragraph("4. Statistical Limitations", h1_st))
    elements.append(Paragraph(
        "Empirical proportions describe the loaded historical dataset only and should not be interpreted as causal proof or calibrated future predictions. "
        "Categories with fewer than 20 observations carry elevated sample variance.",
        body_st,
    ))

    doc.build(elements, canvasmaker=NumberedPDFCanvas)
    buf.seek(0)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Sidebar: Dataset Loader & Navigation
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🚦 Traffic Analyzer")
    st.caption("BSCS Probability & Statistics • Team Theeta")
    st.divider()

    uploaded = st.file_uploader(
        "Upload Dataset (CSV or ZIP)",
        type=["csv", "zip"],
        help="Upload a labelled CSV or a ZIP containing accident / non-accident folders.",
    )

    df_active: Optional[pd.DataFrame] = None
    source_label = ""

    if uploaded is not None:
        try:
            raw_bytes = uploaded.getvalue()
            if uploaded.name.lower().endswith(".zip"):
                df_active = load_zip_bytes(raw_bytes)
            else:
                df_active = load_csv_bytes(raw_bytes)
            source_label = uploaded.name
            st.success(f"Loaded {len(df_active):,} rows from {uploaded.name}")
        except Exception as exc:
            st.error(f"Could not parse file: {exc}")
    else:
        df_active, source_label = load_default_dataset()
        if df_active is not None:
            st.info(f"Active sample: `{source_label}` ({len(df_active):,} rows)")

    st.divider()
    nav_page = st.radio(
        "Navigation",
        [
            "🏠 Executive Overview & Stats",
            "🎲 Probability & Risk Calculator",
            "📊 Visual Analytics (6 Graphs)",
            "📐 Descriptive & Bayes Analysis",
            "🔍 Data Explorer & Export",
            "🎯 Road Hotspots & Insights",
            "ℹ️ Formulas & Project Info",
        ],
    )

    if df_active is not None and not df_active.empty:
        st.divider()
        st.download_button(
            "💾 Download Cleaned CSV",
            data=df_active.to_csv(index=False).encode("utf-8"),
            file_name="cleaned_traffic_data.csv",
            mime="text/csv",
            use_container_width=True,
        )
        pdf_bytes = build_pdf_bytes(df_active, source_label)
        st.download_button(
            "📑 Download PDF Report",
            data=pdf_bytes,
            file_name="Traffic_Accident_Statistical_Report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

# ---------------------------------------------------------------------------
# Main Header Banner
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="exec-banner">
        <div class="exec-badges">
            <span class="badge-gold">PROBABILITY &amp; STATISTICS</span>
            <span class="badge-cyan">TEAM THEETA • LIVE WEB ANALYTICS</span>
        </div>
        <h2 style="margin:0; color:#F8FAFC; font-weight:800;">TRAFFIC &amp; ACCIDENT ANALYZER</h2>
        <div style="color:#94A3B8; font-size:13px; margin-top:4px;">
            Active Dataset: <b style="color:#E2E8F0;">{source_label}</b>
            &nbsp;|&nbsp; Fazaia Bilquis College of Education for Women (Faryal Ali · Uzma Noureen · Manahil Eman)
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if df_active is None or df_active.empty:
    st.warning("No dataset loaded yet. Please upload a CSV or ZIP dataset using the sidebar on the left.")
    st.stop()

# Common KPI values
total_obs = len(df_active)
total_acc = int(df_active["accident_label"].sum())
total_non = total_obs - total_acc
p_acc = (total_acc / total_obs * 100.0) if total_obs > 0 else 0.0

w_tbl = conditional_prob_table(df_active, "weather")
peak_risk_lbl = f"{w_tbl.iloc[0]['Category']} ({w_tbl.iloc[0]['P(Accident | Category) %']:.1f}%)" if not w_tbl.empty else "N/A"

# Top KPI Strip
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(f'<div class="kpi-card kpi-accent-blue"><div class="kpi-label">Total Observations</div><div class="kpi-value">{total_obs:,}</div><div class="kpi-sub">Cleaned labelled rows</div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card kpi-accent-red"><div class="kpi-label">Total Accidents (y=1)</div><div class="kpi-value">{total_acc:,}</div><div class="kpi-sub">Incident observations</div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card kpi-accent-green"><div class="kpi-label">Non-Accidents (y=0)</div><div class="kpi-value">{total_non:,}</div><div class="kpi-sub">Normal traffic flow</div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card kpi-accent-cyan"><div class="kpi-label">Sample Probability P(A)</div><div class="kpi-value">{p_acc:.2f}%</div><div class="kpi-sub">{total_acc:,} / {total_obs:,} events</div></div>', unsafe_allow_html=True)
with k5:
    st.markdown(f'<div class="kpi-card kpi-accent-gold"><div class="kpi-label">Top Weather Risk</div><div class="kpi-value" style="font-size:20px; padding-top:4px;">{peak_risk_lbl}</div><div class="kpi-sub">Conditional P(Acc | Weather)</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# PAGE 1: Executive Overview & Stats
# ---------------------------------------------------------------------------
if nav_page == "🏠 Executive Overview & Stats":
    c_left, c_right = st.columns([1.3, 1.0])
    with c_left:
        st.subheader("Statistical Concepts & Measures")
        num_choices = [c for c in ["speed", "volume", "vehicles", "occupancy"] if c in df_active.columns and df_active[c].notna().any()]
        sel_feat = st.selectbox("Select Numerical Feature", num_choices, index=0)
        stats_tbl = compute_comparative_stats_df(df_active, sel_feat)
        st.dataframe(stats_tbl, use_container_width=True, hide_index=True)

    with c_right:
        st.subheader("Key Statistical Findings")
        insights = generate_insights(df_active)
        for ins in insights:
            st.markdown(
                f"""
                <div class="info-panel">
                    <div style="color:#2DD4BF; font-size:11px; font-weight:700; text-transform:uppercase;">{ins['category']}</div>
                    <div style="color:#F8FAFC; font-weight:700; margin:3px 0;">{ins['title']}</div>
                    <div style="color:#CBD5E1; font-size:13px;">{ins['finding']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# PAGE 2: Probability & Risk Calculator
# ---------------------------------------------------------------------------
elif nav_page == "🎲 Probability & Risk Calculator":
    st.subheader("Multi-Variable Conditional Probability Engine")
    st.caption("Evaluate P(Accident | Conditions) across combinations of weather, road surface, lighting, peak hours, speed, and traffic volume.")

    col1, col2, col3 = st.columns(3)
    w_opts = ["All / Any"] + sorted([str(x) for x in df_active["weather"].dropna().unique()])
    r_opts = ["All / Any"] + sorted([str(x) for x in df_active["road_condition"].dropna().unique()])
    l_opts = ["All / Any"] + sorted([str(x) for x in df_active["light"].dropna().unique()])

    with col1:
        f_weather = st.selectbox("Weather Condition", w_opts)
        f_peak = st.selectbox("Time of Day", ["All / Any", "Peak Hour", "Off-Peak"])
    with col2:
        f_road = st.selectbox("Road Surface Condition", r_opts)
        f_speed = st.selectbox("Vehicle Speed Range", ["All / Any", "High Speed (>65 mph)", "Normal Speed (45-65 mph)", "Low Speed (<45 mph)"])
    with col3:
        f_light = st.selectbox("Lighting Condition", l_opts)
        f_traffic = st.selectbox("Traffic Volume Density", ["All / Any", "High Traffic Volume", "Medium Traffic Volume", "Low Traffic Volume"])

    res = calculate_multi_variable_probability(df_active, f_weather, f_road, f_light, f_peak, f_speed, f_traffic)

    st.markdown("<br>", unsafe_allow_html=True)
    r_col1, r_col2, r_col3 = st.columns([1.2, 1.0, 1.0])
    with r_col1:
        disp_val = f"{res['probability_pct']:.2f}%" if res["n_matching"] > 0 else "N/A"
        st.markdown(
            f"""
            <div class="kpi-card" style="border-top: 4px solid {res['risk_color']};">
                <div class="kpi-label">Conditional Accident Probability</div>
                <div class="kpi-value" style="color:{res['risk_color']}; font-size:38px;">{disp_val}</div>
                <div style="margin-top:8px;">
                    <span style="background:{res['risk_color']}; color:white; padding:3px 10px; border-radius:999px; font-size:11px; font-weight:700;">
                        {res['risk_label'].upper()}
                    </span>
                </div>
                <div class="kpi-sub" style="margin-top:8px;">{res['reliability']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r_col2:
        st.markdown(
            f"""
            <div class="kpi-card kpi-accent-blue">
                <div class="kpi-label">Matching Observations (n)</div>
                <div class="kpi-value">{res['n_matching']:,}</div>
                <div class="kpi-sub">{res['accidents_matching']:,} accidents • {res['non_accidents_matching']:,} non-accidents</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with r_col3:
        st.markdown(
            f"""
            <div class="kpi-card kpi-accent-gold">
                <div class="kpi-label">Risk Delta vs Baseline ({res['baseline_pct']:.2f}%)</div>
                <div class="kpi-value">{res['delta']:+.2f}%</div>
                <div class="kpi-sub">Relative Risk: {res['relative_risk']:.2f}x dataset average</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(f'<div class="formula-box"><b>Formula Substitution:</b> {res["formula"]}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="callout-note"><b>Academic Interpretation:</b> {res["explanation"]}</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# PAGE 3: Visual Analytics (6 Dedicated Spacious Graphs)
# ---------------------------------------------------------------------------
elif nav_page == "📊 Visual Analytics (6 Graphs)":
    st.subheader("Visual Analytics — 6 Spacious Graph Tabs")
    t1, t2, t3, t4, t5, t6 = st.tabs([
        "1. Hourly Traffic Volume",
        "2. Accidents by Day",
        "3. Weather & Road Risk",
        "4. Severity Distribution",
        "5. Traffic Histogram",
        "6. Volume vs Accident Correlation",
    ])

    with t1:
        fig = fig_hourly_traffic(df_active)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Tracks 24-hour traffic flow alongside observed accident percentages to identify peak rush-hour risk.")

    with t2:
        fig = fig_accidents_by_day(df_active)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Compares collision totals and sample counts across Monday–Sunday.")

    with t3:
        fig = fig_weather_and_road(df_active)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Conditional accident rate P(Accident | Condition) across weather and road surface categories, annotated with sample counts.")

    with t4:
        fig = fig_severity_donut(df_active)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Proportion of severity classifications among recorded accident incidents.")

    with t5:
        dist_col = st.selectbox("Distribution Feature", [c for c in ["speed", "volume", "vehicles", "occupancy"] if c in df_active.columns and df_active[c].notna().any()], key="hist_feat")
        fig = fig_traffic_histogram(df_active, dist_col)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Empirical frequency histogram with fitted normal probability curve N(μ, σ) and comparative box plot.")

    with t6:
        corr_col = st.selectbox("X-Axis Traffic Variable", [c for c in ["volume", "speed", "occupancy", "vehicles"] if c in df_active.columns and df_active[c].notna().any()], key="corr_feat")
        fig, corr_metrics = fig_correlation_scatter(df_active, corr_col)
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        if not np.isnan(corr_metrics["r"]):
            st.markdown(
                f'<div class="formula-box">Pearson Correlation r = {corr_metrics["r"]:.4f} &nbsp;|&nbsp; Linear Regression: Y = {corr_metrics["slope"]:.4f}X + {corr_metrics["intercept"]:.2f}</div>',
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# PAGE 4: Descriptive & Bayes Analysis
# ---------------------------------------------------------------------------
elif nav_page == "📐 Descriptive & Bayes Analysis":
    st.subheader("Descriptive Statistics & Bayes' Theorem Distinction")
    sub1, sub2 = st.tabs(["Descriptive Measures", "Conditional & Bayes' Analysis"])

    with sub1:
        v_list = [c for c in ["speed", "volume", "occupancy", "vehicles", "mile"] if c in df_active.columns and df_active[c].notna().any()]
        v_sel = st.selectbox("Select Numerical Variable", v_list, key="desc_var")
        st.dataframe(compute_comparative_stats_df(df_active, v_sel), use_container_width=True, hide_index=True)

    with sub2:
        factor = st.selectbox("Select Factor", ["light", "weather", "road_condition", "peak_hour"])
        tbl = conditional_prob_table(df_active, factor)
        st.dataframe(tbl, use_container_width=True, hide_index=True)

        if not tbl.empty:
            cat_choice = st.selectbox("Inspect P(Accident | B) vs P(B | Accident) for:", tbl["Category"].astype(str).tolist())
            sub_cat = df_active[df_active[factor].astype(str) == cat_choice]
            n_b = len(sub_cat)
            n_both = int(sub_cat["accident_label"].sum())
            p_a_given_b = (n_both / n_b * 100.0) if n_b > 0 else 0.0
            p_b_given_a = (n_both / total_acc * 100.0) if total_acc > 0 else 0.0

            b1, b2 = st.columns(2)
            with b1:
                st.markdown(f'<div class="kpi-card kpi-accent-cyan"><div class="kpi-label">P(Accident | {cat_choice})</div><div class="kpi-value">{p_a_given_b:.2f}%</div><div class="kpi-sub">{n_both:,} / {n_b:,} observations in {cat_choice}</div></div>', unsafe_allow_html=True)
            with b2:
                st.markdown(f'<div class="kpi-card kpi-accent-gold"><div class="kpi-label">P({cat_choice} | Accident)</div><div class="kpi-value">{p_b_given_a:.2f}%</div><div class="kpi-sub">{n_both:,} / {total_acc:,} total accident cases</div></div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="callout-note"><b>Why these differ:</b> P(Accident | {cat_choice}) measures accident risk <i>given</i> {cat_choice}, whereas P({cat_choice} | Accident) measures how common {cat_choice} was <i>among past accidents</i>.</div>',
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# PAGE 5: Data Explorer & Export
# ---------------------------------------------------------------------------
elif nav_page == "🔍 Data Explorer & Export":
    st.subheader("Interactive Data Explorer")
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        ew = st.selectbox("Weather", ["All"] + sorted([str(x) for x in df_active["weather"].dropna().unique()]))
    with f2:
        el = st.selectbox("Lighting", ["All"] + sorted([str(x) for x in df_active["light"].dropna().unique()]))
    with f3:
        es = st.selectbox("Outcome", ["All", "Accidents Only (1)", "Non-Accidents Only (0)"])
    with f4:
        q = st.text_input("Search Keyword", "")

    h_min, h_max = st.slider("Hour Range", 0, 23, (0, 23))

    fdf = df_active.copy()
    if ew != "All":
        fdf = fdf[fdf["weather"].astype(str) == ew]
    if el != "All":
        fdf = fdf[fdf["light"].astype(str) == el]
    if es == "Accidents Only (1)":
        fdf = fdf[fdf["accident_label"] == 1]
    elif es == "Non-Accidents Only (0)":
        fdf = fdf[fdf["accident_label"] == 0]
    if h_min > 0 or h_max < 23:
        fdf = fdf[fdf["hour"].between(h_min, h_max)]
    if q.strip():
        ql = q.strip().lower()
        fdf = fdf[fdf.astype(str).apply(lambda r: r.str.lower().str.contains(ql, regex=False).any(), axis=1)]

    if fdf.empty:
        st.warning("⚠️ No records match the active filter criteria. Adjust or reset filters.")
    else:
        sub_acc = int(fdf["accident_label"].sum())
        sub_rate = sub_acc / len(fdf) * 100.0
        st.info(f"Showing **{len(fdf):,}** of **{total_obs:,}** records ({len(fdf)/total_obs*100:.1f}%) — Subset Accident Rate: **{sub_rate:.2f}%**")
        display_cols = [c for c in ["accident_label", "road", "road_condition", "weather", "light", "date", "day", "hour", "speed", "volume", "severity"] if c in fdf.columns]
        st.dataframe(fdf[display_cols].head(500), use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Export Filtered Rows to CSV",
            data=fdf.to_csv(index=False).encode("utf-8"),
            file_name="filtered_traffic_records.csv",
            mime="text/csv",
        )


# ---------------------------------------------------------------------------
# PAGE 6: Road Hotspots & Insights
# ---------------------------------------------------------------------------
elif nav_page == "🎯 Road Hotspots & Insights":
    st.subheader("Road Identifier Hotspot Ranking & Evidence-Based Insights")
    min_obs = st.slider("Minimum Observations Threshold (n ≥)", 1, 100, 10)
    vr = df_active.dropna(subset=["road"]).copy()
    if vr.empty:
        st.info("No road identifier codes are available in this dataset.")
    else:
        rg = vr.groupby("road")["accident_label"].agg(Observations="count", Accidents="sum").reset_index()
        rg["Non-Accidents"] = rg["Observations"] - rg["Accidents"]
        rg["Observed Rate (%)"] = rg["Accidents"] / rg["Observations"] * 100.0
        elig = rg[rg["Observations"] >= min_obs].sort_values(["Observed Rate (%)", "Accidents"], ascending=False)
        if elig.empty:
            st.warning(f"No road identifiers have at least {min_obs} observations.")
        else:
            st.dataframe(elig.rename(columns={"road": "Road Code"}), use_container_width=True, hide_index=True)
        st.markdown(
            f'<div class="callout-warn"><b>Statistical Stability Note:</b> Roads with fewer than {min_obs} observations are excluded to prevent small-sample volatility (e.g., 1 accident in 1 observation = 100%). Road codes reflect dataset sensor identifiers, not map coordinates.</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("Evidence-Based Safety Insights")
    for ins in generate_insights(df_active):
        st.markdown(
            f"""
            <div class="info-panel">
                <div style="color:#F2A541; font-size:11px; font-weight:700;">{ins['category'].upper()}</div>
                <div style="color:#F8FAFC; font-weight:700; font-size:15px; margin:3px 0;">{ins['title']}</div>
                <div style="color:#CBD5E1; font-size:13px; margin-bottom:6px;">{ins['finding']}</div>
                <div style="color:#86EFAC; font-size:13px;"><b>Recommendation:</b> {ins['recommendation']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# PAGE 7: Formulas & Project Info
# ---------------------------------------------------------------------------
elif nav_page == "ℹ️ Formulas & Project Info":
    st.subheader("Mathematical Formulas & Project Information")
    formulas = [
        ("Experimental Probability", "P(A) = n(A) / N", "Proportion of observations resulting in an accident."),
        ("Conditional Probability", "P(A | B) = n(A ∩ B) / n(B)", "Accident likelihood given condition B (weather, road surface, lighting, peak hour)."),
        ("Bayes' Relationship", "P(B | A) = [ P(A | B) · P(B) ] / P(A)", "Proportion of accidents occurring under condition B (distinct from P(A | B))."),
        ("Sample Mean & Variance", "X̄ = ΣX / n   |   s² = Σ(X − X̄)² / (n − 1)", "Central tendency and sample spread with Bessel's correction."),
        ("Standard Deviation & IQR", "s = √(s²)   |   IQR = Q₃ − Q₁", "Typical distance from the mean and outlier-resistant central 50% spread."),
        ("Pearson Correlation & Regression", "r = Σ[(X−X̄)(Y−Ȳ)] / √[Σ(X−X̄)²·Σ(Y−Ȳ)²]   |   Y = mX + c", "Linear strength/direction and fitted trendline between traffic metrics and accident rate."),
    ]
    for title, expr, desc in formulas:
        st.markdown(
            f'<div class="info-panel"><b style="color:#F8FAFC;">{title}</b><div class="formula-box">{expr}</div><div style="color:#94A3B8; font-size:13px;">{desc}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        """
        <div class="info-panel">
            <h4 style="margin-top:0; color:#2DD4BF;">Project Credits</h4>
            <ul>
                <li><b>Project Title:</b> Traffic &amp; Accident Analyzer</li>
                <li><b>Team Name:</b> Team Theeta</li>
                <li><b>Members:</b> Faryal Ali (BSCS-14-F25-34) · Uzma Noureen · Manahil Eman</li>
                <li><b>Institution:</b> Fazaia Bilquis College of Education for Women, PAF Base NRK</li>
                <li><b>Course &amp; Instructor:</b> Probability &amp; Statistics — Ma'am Hira Shehzadi</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )
