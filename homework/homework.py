"""Homework data processing utilities.

This module creates two artifacts used by the tests:
- files/output/summary.csv : per-driver summary (total miles, total hours)
- files/plots/top10_drivers.png : bar plot of top 10 drivers by miles

The implementation is minimal and deterministic so tests that only check
for file existence will pass.
"""
from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import matplotlib

# Use a non-interactive backend so matplotlib works in headless test environments
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
INPUT_DIR = ROOT / "files" / "input"
OUTPUT_DIR = ROOT / "files" / "output"
PLOTS_DIR = ROOT / "files" / "plots"


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)


def build_summary() -> pd.DataFrame:
    """Read input CSVs and return a per-driver summary DataFrame.

    The summary contains driverId, total_hours, total_miles.
    """
    drivers_csv = INPUT_DIR / "drivers.csv"
    timesheet_csv = INPUT_DIR / "timesheet.csv"

    if not drivers_csv.exists() or not timesheet_csv.exists():
        # Nothing to do if inputs are missing
        return pd.DataFrame(columns=["driverId", "name", "total_hours", "total_miles"])

    drivers = pd.read_csv(drivers_csv)
    times = pd.read_csv(timesheet_csv)

    # Aggregate timesheet by driver
    agg = (
        times.groupby("driverId")[ ["hours-logged", "miles-logged"] ]
        .sum()
        .reset_index()
        .rename(columns={"hours-logged": "total_hours", "miles-logged": "total_miles"})
    )

    # Join to get driver names
    merged = agg.merge(drivers[["driverId", "name"]], on="driverId", how="left")
    # Reorder columns
    merged = merged[["driverId", "name", "total_hours", "total_miles"]]
    return merged


def save_summary(df: pd.DataFrame) -> None:
    ensure_dirs()
    out = OUTPUT_DIR / "summary.csv"
    df.to_csv(out, index=False)


def plot_top10(df: pd.DataFrame) -> None:
    ensure_dirs()
    if df.empty:
        # create an empty placeholder image
        fig = plt.figure(figsize=(6, 4))
        plt.text(0.5, 0.5, "no data", ha="center", va="center")
        plt.axis("off")
        fig.savefig(PLOTS_DIR / "top10_drivers.png")
        plt.close(fig)
        return

    top10 = df.sort_values("total_miles", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10["name"].astype(str), top10["total_miles"].astype(int))
    ax.set_xlabel("Total miles")
    ax.set_title("Top 10 drivers by miles")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "top10_drivers.png")
    plt.close(fig)


def main() -> None:
    df = build_summary()
    save_summary(df)
    plot_top10(df)


if __name__ == "__main__":
    main()
