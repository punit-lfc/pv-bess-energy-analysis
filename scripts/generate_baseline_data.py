import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------
# Project paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
FIG_DIR = BASE_DIR / "output" / "figures"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Simulation settings
# -----------------------------
np.random.seed(42)

start_date = "2025-01-01 00:00"
end_date = "2025-12-31 23:00"

pv_capacity_kwp = 100          # 100 kWp PV system
performance_ratio = 0.82       # losses included: inverter, cables, temperature, mismatch
base_load_kw = 35              # base electrical load

timestamps = pd.date_range(start=start_date, end=end_date, freq="h")
df = pd.DataFrame({"timestamp": timestamps})

df["hour"] = df["timestamp"].dt.hour
df["month"] = df["timestamp"].dt.month
df["day_of_year"] = df["timestamp"].dt.dayofyear

# -----------------------------
# Synthetic irradiance profile
# -----------------------------
# Daylight shape: zero at night, peak around midday
daylight_factor = np.maximum(0, np.sin((df["hour"] - 6) / 12 * np.pi))

# Seasonal factor: higher in summer, lower in winter
seasonal_factor = 0.55 + 0.45 * np.sin((df["day_of_year"] - 80) / 365 * 2 * np.pi)

# Random weather/cloud factor
cloud_factor = np.random.normal(loc=0.85, scale=0.18, size=len(df))
cloud_factor = np.clip(cloud_factor, 0.25, 1.10)

df["irradiance_w_m2"] = 1000 * daylight_factor * seasonal_factor * cloud_factor
df["irradiance_w_m2"] = df["irradiance_w_m2"].clip(lower=0)

# -----------------------------
# Synthetic temperature profile
# -----------------------------
seasonal_temp = 14 + 11 * np.sin((df["day_of_year"] - 100) / 365 * 2 * np.pi)
daily_temp = 4 * np.sin((df["hour"] - 8) / 24 * 2 * np.pi)
noise_temp = np.random.normal(0, 1.5, len(df))

df["temperature_c"] = seasonal_temp + daily_temp + noise_temp

# -----------------------------
# PV generation model
# -----------------------------
# Simplified formula:
# PV power = capacity * irradiance / 1000 * performance ratio
df["pv_generation_kw"] = (
    pv_capacity_kwp
    * (df["irradiance_w_m2"] / 1000)
    * performance_ratio
)

# -----------------------------
# Load profile
# -----------------------------
# Higher load during working hours
working_hour_factor = np.where(
    (df["hour"] >= 8) & (df["hour"] <= 19),
    1.35,
    0.75
)

# Slightly higher load in winter/summer due to HVAC
hvac_factor = 1 + 0.12 * np.abs(df["temperature_c"] - 18) / 18

random_load_noise = np.random.normal(0, 3, len(df))

df["load_kw"] = base_load_kw * working_hour_factor * hvac_factor + random_load_noise
df["load_kw"] = df["load_kw"].clip(lower=10)

# -----------------------------
# Baseline energy balance without battery
# -----------------------------
df["direct_self_consumption_kw"] = np.minimum(df["pv_generation_kw"], df["load_kw"])
df["grid_import_kw"] = np.maximum(df["load_kw"] - df["pv_generation_kw"], 0)
df["grid_export_kw"] = np.maximum(df["pv_generation_kw"] - df["load_kw"], 0)

# -----------------------------
# KPI calculation
# -----------------------------
total_pv_mwh = df["pv_generation_kw"].sum() / 1000
total_load_mwh = df["load_kw"].sum() / 1000
self_consumed_mwh = df["direct_self_consumption_kw"].sum() / 1000
grid_import_mwh = df["grid_import_kw"].sum() / 1000
grid_export_mwh = df["grid_export_kw"].sum() / 1000

self_consumption_rate = self_consumed_mwh / total_pv_mwh * 100
self_sufficiency_rate = self_consumed_mwh / total_load_mwh * 100

kpis = pd.DataFrame({
    "KPI": [
        "PV installed capacity",
        "Annual PV generation",
        "Annual electricity demand",
        "Direct self-consumed PV energy",
        "Grid import",
        "Grid export",
        "Self-consumption rate",
        "Self-sufficiency rate"
    ],
    "Value": [
        pv_capacity_kwp,
        round(total_pv_mwh, 2),
        round(total_load_mwh, 2),
        round(self_consumed_mwh, 2),
        round(grid_import_mwh, 2),
        round(grid_export_mwh, 2),
        round(self_consumption_rate, 2),
        round(self_sufficiency_rate, 2)
    ],
    "Unit": [
        "kWp",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "%",
        "%"
    ]
})

# -----------------------------
# Save outputs
# -----------------------------
df.to_csv(RAW_DIR / "pv_load_timeseries_without_bess.csv", index=False)
kpis.to_excel(PROCESSED_DIR / "baseline_kpis_without_bess.xlsx", index=False)

# -----------------------------
# Plot one example week
# -----------------------------
example_week = df[
    (df["timestamp"] >= "2025-06-01") &
    (df["timestamp"] < "2025-06-08")
]

plt.figure(figsize=(12, 6))
plt.plot(example_week["timestamp"], example_week["pv_generation_kw"], label="PV generation")
plt.plot(example_week["timestamp"], example_week["load_kw"], label="Load demand")
plt.plot(example_week["timestamp"], example_week["grid_export_kw"], label="Grid export")
plt.plot(example_week["timestamp"], example_week["grid_import_kw"], label="Grid import")

plt.title("Baseline PV and Load Profile - Without BESS")
plt.xlabel("Timestamp")
plt.ylabel("Power [kW]")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(FIG_DIR / "step1_baseline_pv_load_profile.png", dpi=300)
plt.show()

print("\nStep 1 completed successfully.")
print("\nBaseline KPIs:")
print(kpis)