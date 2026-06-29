import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# Project paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "output" / "figures"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Load Step 2 simulation data
# -----------------------------
input_file = PROCESSED_DIR / "pv_bess_simulation_results.csv"

if not input_file.exists():
    raise FileNotFoundError(
        f"Input file not found: {input_file}\n"
        "Please complete Step 2 first."
    )

df = pd.read_csv(input_file)
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["date"] = df["timestamp"].dt.date
df["hour"] = df["timestamp"].dt.hour

# -----------------------------
# Create expected PV generation benchmark
# -----------------------------
# Simplified expected PV:
# same irradiance-based logic, but without random operational losses.
# This acts as a technical benchmark for anomaly detection.

performance_ratio_expected = 0.82
pv_capacity_kwp = 100

df["expected_pv_kw"] = (
    pv_capacity_kwp
    * (df["irradiance_w_m2"] / 1000)
    * performance_ratio_expected
)

# -----------------------------
# Inject artificial anomalies for portfolio demonstration
# -----------------------------
# In a real project, these would come from actual monitoring data.
# Here we simulate some operational issues.

df["pv_generation_kw_original"] = df["pv_generation_kw"]

# Anomaly 1: PV underperformance for 3 days, possible soiling/inverter issue
mask_pv_underperformance = (
    (df["timestamp"] >= "2025-07-10") &
    (df["timestamp"] < "2025-07-13") &
    (df["irradiance_w_m2"] > 300)
)
df.loc[mask_pv_underperformance, "pv_generation_kw"] *= 0.65

# Anomaly 2: one inverter-like midday drop, possible inverter trip
mask_midday_drop = (
    (df["timestamp"] >= "2025-08-05 11:00") &
    (df["timestamp"] <= "2025-08-05 14:00")
)
df.loc[mask_midday_drop, "pv_generation_kw"] *= 0.20

# Recalculate energy balance impact after injected PV anomalies
df["direct_self_consumption_kw_after_anomaly"] = np.minimum(
    df["pv_generation_kw"],
    df["load_kw"]
)

df["grid_import_after_anomaly_kw"] = np.maximum(
    df["load_kw"] - df["pv_generation_kw"],
    0
)

df["grid_export_after_anomaly_kw"] = np.maximum(
    df["pv_generation_kw"] - df["load_kw"],
    0
)

# -----------------------------
# Hourly anomaly flags
# -----------------------------

# PV performance ratio against expected PV
df["pv_performance_ratio_hourly"] = np.where(
    df["expected_pv_kw"] > 5,
    df["pv_generation_kw"] / df["expected_pv_kw"],
    np.nan
)

# Flag 1: PV underperformance during meaningful irradiance
df["flag_pv_underperformance"] = np.where(
    (df["irradiance_w_m2"] > 300) &
    (df["pv_performance_ratio_hourly"] < 0.75),
    1,
    0
)

# Flag 2: High grid import spike
grid_import_threshold = df["grid_import_after_anomaly_kw"].quantile(0.95)

df["flag_grid_import_spike"] = np.where(
    df["grid_import_after_anomaly_kw"] > grid_import_threshold,
    1,
    0
)

# Flag 3: Battery inactive while both PV surplus and load deficit exist over the day
# Hourly version: battery not charging during surplus, or not discharging during deficit.
df["flag_bess_not_charging_when_surplus"] = np.where(
    (df["pv_generation_kw"] > df["load_kw"]) &
    (df["battery_charge_kw"] < 1),
    1,
    0
)

df["flag_bess_not_discharging_when_deficit"] = np.where(
    (df["load_kw"] > df["pv_generation_kw"]) &
    (df["battery_soc_percent"] > 20) &
    (df["battery_discharge_kw"] < 1),
    1,
    0
)

# Flag 4: SoC near full for too many hours
df["flag_soc_near_full"] = np.where(
    df["battery_soc_percent"] > 93,
    1,
    0
)

# Flag 5: SoC near minimum for too many hours
df["flag_soc_near_minimum"] = np.where(
    df["battery_soc_percent"] < 12,
    1,
    0
)

# -----------------------------
# Daily maintenance summary
# -----------------------------
daily = df.groupby("date").agg(
    pv_generation_kwh=("pv_generation_kw", "sum"),
    expected_pv_kwh=("expected_pv_kw", "sum"),
    load_kwh=("load_kw", "sum"),
    grid_import_kwh=("grid_import_after_anomaly_kw", "sum"),
    grid_export_kwh=("grid_export_after_anomaly_kw", "sum"),
    pv_underperformance_hours=("flag_pv_underperformance", "sum"),
    grid_import_spike_hours=("flag_grid_import_spike", "sum"),
    bess_not_charging_hours=("flag_bess_not_charging_when_surplus", "sum"),
    bess_not_discharging_hours=("flag_bess_not_discharging_when_deficit", "sum"),
    soc_near_full_hours=("flag_soc_near_full", "sum"),
    soc_near_minimum_hours=("flag_soc_near_minimum", "sum"),
).reset_index()

daily["daily_pv_performance_ratio"] = np.where(
    daily["expected_pv_kwh"] > 10,
    daily["pv_generation_kwh"] / daily["expected_pv_kwh"],
    np.nan
)

# -----------------------------
# Maintenance priority logic
# -----------------------------
def classify_maintenance_priority(row):
    if row["pv_underperformance_hours"] >= 3 and row["daily_pv_performance_ratio"] < 0.75:
        return "High - PV underperformance investigation"
    elif row["grid_import_spike_hours"] >= 4:
        return "Medium - grid import/load spike review"
    elif row["soc_near_full_hours"] >= 10:
        return "Medium - BESS oversized or poor discharge strategy"
    elif row["soc_near_minimum_hours"] >= 10:
        return "Medium - BESS undersized or excessive discharge"
    elif row["bess_not_charging_hours"] >= 3:
        return "Low/Medium - BESS charging logic check"
    elif row["bess_not_discharging_hours"] >= 3:
        return "Low/Medium - BESS discharge logic check"
    else:
        return "Normal"

daily["maintenance_priority"] = daily.apply(classify_maintenance_priority, axis=1)

# Filter only abnormal days
abnormal_days = daily[daily["maintenance_priority"] != "Normal"].copy()

# -----------------------------
# Save outputs
# -----------------------------
df.to_csv(PROCESSED_DIR / "step4_hourly_anomaly_flags.csv", index=False)
daily.to_excel(PROCESSED_DIR / "step4_daily_maintenance_summary.xlsx", index=False)
abnormal_days.to_excel(PROCESSED_DIR / "step4_abnormal_days_for_maintenance.xlsx", index=False)

# -----------------------------
# Plot 1: PV anomaly period
# -----------------------------
pv_anomaly_period = df[
    (df["timestamp"] >= "2025-07-08") &
    (df["timestamp"] < "2025-07-15")
]

plt.figure(figsize=(12, 6))
plt.plot(pv_anomaly_period["timestamp"], pv_anomaly_period["expected_pv_kw"], label="Expected PV")
plt.plot(pv_anomaly_period["timestamp"], pv_anomaly_period["pv_generation_kw"], label="Actual PV with anomaly")
plt.title("PV Underperformance Detection")
plt.xlabel("Timestamp")
plt.ylabel("Power [kW]")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIG_DIR / "step4_pv_underperformance_detection.png", dpi=300)
plt.show()

# -----------------------------
# Plot 2: Inverter-like midday drop
# -----------------------------
midday_drop_period = df[
    (df["timestamp"] >= "2025-08-05 00:00") &
    (df["timestamp"] < "2025-08-06 00:00")
]

plt.figure(figsize=(12, 6))
plt.plot(midday_drop_period["timestamp"], midday_drop_period["expected_pv_kw"], label="Expected PV")
plt.plot(midday_drop_period["timestamp"], midday_drop_period["pv_generation_kw"], label="Actual PV")
plt.title("Midday PV Drop - Possible Inverter Trip")
plt.xlabel("Timestamp")
plt.ylabel("Power [kW]")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIG_DIR / "step4_midday_pv_drop_detection.png", dpi=300)
plt.show()

# -----------------------------
# Plot 3: Daily PV performance ratio
# -----------------------------
plt.figure(figsize=(12, 5))
plt.plot(pd.to_datetime(daily["date"]), daily["daily_pv_performance_ratio"])
plt.axhline(y=0.75, linestyle="--", label="Underperformance threshold")
plt.title("Daily PV Performance Ratio")
plt.xlabel("Date")
plt.ylabel("Actual PV / Expected PV")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIG_DIR / "step4_daily_pv_performance_ratio.png", dpi=300)
plt.show()

# -----------------------------
# Create maintenance text report
# -----------------------------
total_abnormal_days = len(abnormal_days)
high_priority_days = abnormal_days[
    abnormal_days["maintenance_priority"].str.contains("High", case=False, na=False)
]

report_text = f"""
PV-BESS Maintenance-Oriented Anomaly Detection - Step 4

Purpose:
This step uses energy monitoring data to identify abnormal behaviour in a PV-BESS system.
The analysis compares actual PV generation with expected PV generation and creates technical flags for maintenance review.

Main anomaly types analysed:
1. PV underperformance during high irradiance hours
2. Midday PV generation drop, possible inverter trip
3. Grid import spikes
4. BESS not charging during PV surplus
5. BESS not discharging during load deficit
6. Battery SoC remaining near full or near minimum for many hours

Results:
- Total abnormal days detected: {total_abnormal_days}
- High-priority PV investigation days: {len(high_priority_days)}

Technical interpretation:
PV underperformance during high irradiance may indicate soiling, inverter issues, string mismatch, shading, sensor problems,
curtailment, or incorrect system configuration.
A midday sudden drop is more suspicious than a gradual seasonal reduction, because it may indicate inverter trip or temporary failure.
Battery SoC patterns help understand whether the BESS is correctly sized and whether the EMS control strategy is effective.

Recommended maintenance actions:
- Check inverter alarms and event logs during flagged PV underperformance days
- Compare string-level or inverter-level production if available
- Check irradiance sensor quality and timestamp alignment
- Verify EMS logic if the battery is not charging during surplus PV
- Review battery sizing or discharge strategy if SoC remains near full for long periods
- Review battery capacity or operating rules if SoC remains near minimum for long periods

Conclusion:
The analysis demonstrates how operational energy data can support predictive and corrective maintenance.
It helps prioritize technical checks instead of sending maintenance teams without evidence.
"""

with open(REPORT_DIR / "step4_maintenance_anomaly_report.txt", "w", encoding="utf-8") as f:
    f.write(report_text)

print("\nStep 4 completed successfully.")
print("\nAbnormal days detected:")
print(abnormal_days[[
    "date",
    "daily_pv_performance_ratio",
    "pv_underperformance_hours",
    "grid_import_spike_hours",
    "soc_near_full_hours",
    "soc_near_minimum_hours",
    "maintenance_priority"
]].head(20))