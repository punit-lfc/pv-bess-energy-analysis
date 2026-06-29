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

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Load Step 1 data
# -----------------------------
input_file = RAW_DIR / "pv_load_timeseries_without_bess.csv"

if not input_file.exists():
    raise FileNotFoundError(
        f"Input file not found: {input_file}\n"
        "Please complete Step 1 first and check the file name."
    )

df = pd.read_csv(input_file)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# -----------------------------
# BESS technical assumptions
# -----------------------------
bess_capacity_kwh = 150          # Battery energy capacity
bess_power_kw = 60               # Maximum charge/discharge power
initial_soc_percent = 50         # Initial SoC
min_soc_percent = 10             # Minimum allowed SoC
max_soc_percent = 95             # Maximum allowed SoC

round_trip_efficiency = 0.90
charge_efficiency = np.sqrt(round_trip_efficiency)
discharge_efficiency = np.sqrt(round_trip_efficiency)

soc_kwh = bess_capacity_kwh * initial_soc_percent / 100
min_soc_kwh = bess_capacity_kwh * min_soc_percent / 100
max_soc_kwh = bess_capacity_kwh * max_soc_percent / 100

# -----------------------------
# Empty result columns
# -----------------------------
battery_charge_kw = []
battery_discharge_kw = []
soc_values_kwh = []
soc_values_percent = []
grid_import_with_bess_kw = []
grid_export_with_bess_kw = []
battery_losses_kw = []

# -----------------------------
# Hourly BESS simulation
# -----------------------------
for _, row in df.iterrows():
    pv = row["pv_generation_kw"]
    load = row["load_kw"]

    surplus = max(pv - load, 0)
    deficit = max(load - pv, 0)

    charge_power = 0
    discharge_power = 0
    import_power = 0
    export_power = 0
    losses = 0

    # Case 1: PV surplus available -> charge battery
    if surplus > 0:
        available_space_input_kwh = (max_soc_kwh - soc_kwh) / charge_efficiency

        charge_power = min(
            surplus,
            bess_power_kw,
            available_space_input_kwh
        )

        stored_energy = charge_power * charge_efficiency
        soc_kwh += stored_energy

        export_power = surplus - charge_power
        losses = charge_power - stored_energy

    # Case 2: Load deficit -> discharge battery
    elif deficit > 0:
        available_discharge_output_kwh = (soc_kwh - min_soc_kwh) * discharge_efficiency

        discharge_power = min(
            deficit,
            bess_power_kw,
            available_discharge_output_kwh
        )

        energy_removed_from_battery = discharge_power / discharge_efficiency
        soc_kwh -= energy_removed_from_battery

        import_power = deficit - discharge_power
        losses = energy_removed_from_battery - discharge_power

    # Save hourly values
    battery_charge_kw.append(charge_power)
    battery_discharge_kw.append(discharge_power)
    soc_values_kwh.append(soc_kwh)
    soc_values_percent.append((soc_kwh / bess_capacity_kwh) * 100)
    grid_import_with_bess_kw.append(import_power)
    grid_export_with_bess_kw.append(export_power)
    battery_losses_kw.append(losses)

# -----------------------------
# Add BESS results to dataframe
# -----------------------------
df["battery_charge_kw"] = battery_charge_kw
df["battery_discharge_kw"] = battery_discharge_kw
df["battery_soc_kwh"] = soc_values_kwh
df["battery_soc_percent"] = soc_values_percent
df["grid_import_with_bess_kw"] = grid_import_with_bess_kw
df["grid_export_with_bess_kw"] = grid_export_with_bess_kw
df["battery_losses_kw"] = battery_losses_kw

# -----------------------------
# KPI calculation
# -----------------------------
total_pv_mwh = df["pv_generation_kw"].sum() / 1000
total_load_mwh = df["load_kw"].sum() / 1000

grid_import_without_bess_mwh = df["grid_import_kw"].sum() / 1000
grid_export_without_bess_mwh = df["grid_export_kw"].sum() / 1000

grid_import_with_bess_mwh = df["grid_import_with_bess_kw"].sum() / 1000
grid_export_with_bess_mwh = df["grid_export_with_bess_kw"].sum() / 1000

battery_charge_mwh = df["battery_charge_kw"].sum() / 1000
battery_discharge_mwh = df["battery_discharge_kw"].sum() / 1000
battery_losses_mwh = df["battery_losses_kw"].sum() / 1000

direct_self_consumption_mwh = df["direct_self_consumption_kw"].sum() / 1000

self_consumed_with_bess_mwh = direct_self_consumption_mwh + battery_charge_mwh
load_supplied_by_pv_and_bess_mwh = direct_self_consumption_mwh + battery_discharge_mwh

self_consumption_without_bess = direct_self_consumption_mwh / total_pv_mwh * 100
self_consumption_with_bess = self_consumed_with_bess_mwh / total_pv_mwh * 100

self_sufficiency_without_bess = direct_self_consumption_mwh / total_load_mwh * 100
self_sufficiency_with_bess = load_supplied_by_pv_and_bess_mwh / total_load_mwh * 100

grid_import_reduction = (
    (grid_import_without_bess_mwh - grid_import_with_bess_mwh)
    / grid_import_without_bess_mwh
    * 100
)

grid_export_reduction = (
    (grid_export_without_bess_mwh - grid_export_with_bess_mwh)
    / grid_export_without_bess_mwh
    * 100
)

equivalent_full_cycles = battery_discharge_mwh * 1000 / bess_capacity_kwh

kpis = pd.DataFrame({
    "KPI": [
        "BESS capacity",
        "BESS power",
        "Round-trip efficiency",
        "Annual PV generation",
        "Annual load demand",
        "Grid import without BESS",
        "Grid import with BESS",
        "Grid import reduction",
        "Grid export without BESS",
        "Grid export with BESS",
        "Grid export reduction",
        "Battery charged energy",
        "Battery discharged energy",
        "Battery losses",
        "Equivalent full cycles",
        "Self-consumption without BESS",
        "Self-consumption with BESS",
        "Self-sufficiency without BESS",
        "Self-sufficiency with BESS"
    ],
    "Value": [
        bess_capacity_kwh,
        bess_power_kw,
        round(round_trip_efficiency * 100, 1),
        round(total_pv_mwh, 2),
        round(total_load_mwh, 2),
        round(grid_import_without_bess_mwh, 2),
        round(grid_import_with_bess_mwh, 2),
        round(grid_import_reduction, 2),
        round(grid_export_without_bess_mwh, 2),
        round(grid_export_with_bess_mwh, 2),
        round(grid_export_reduction, 2),
        round(battery_charge_mwh, 2),
        round(battery_discharge_mwh, 2),
        round(battery_losses_mwh, 2),
        round(equivalent_full_cycles, 1),
        round(self_consumption_without_bess, 2),
        round(self_consumption_with_bess, 2),
        round(self_sufficiency_without_bess, 2),
        round(self_sufficiency_with_bess, 2)
    ],
    "Unit": [
        "kWh",
        "kW",
        "%",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "%",
        "MWh/year",
        "MWh/year",
        "%",
        "MWh/year",
        "MWh/year",
        "MWh/year",
        "cycles/year",
        "%",
        "%",
        "%",
        "%"
    ]
})

# -----------------------------
# Save outputs
# -----------------------------
df.to_csv(PROCESSED_DIR / "pv_bess_simulation_results.csv", index=False)
kpis.to_excel(PROCESSED_DIR / "step2_bess_kpis.xlsx", index=False)

# -----------------------------
# Plot example week
# -----------------------------
example_week = df[
    (df["timestamp"] >= "2025-06-01") &
    (df["timestamp"] < "2025-06-08")
]

plt.figure(figsize=(12, 6))
plt.plot(example_week["timestamp"], example_week["pv_generation_kw"], label="PV generation")
plt.plot(example_week["timestamp"], example_week["load_kw"], label="Load")
plt.plot(example_week["timestamp"], example_week["battery_charge_kw"], label="Battery charge")
plt.plot(example_week["timestamp"], example_week["battery_discharge_kw"], label="Battery discharge")
plt.plot(example_week["timestamp"], example_week["grid_import_with_bess_kw"], label="Grid import with BESS")
plt.plot(example_week["timestamp"], example_week["grid_export_with_bess_kw"], label="Grid export with BESS")

plt.title("PV-BESS Operation - Example Week")
plt.xlabel("Timestamp")
plt.ylabel("Power [kW]")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIG_DIR / "step2_pv_bess_operation_week.png", dpi=300)
plt.show()

# -----------------------------
# Plot SoC
# -----------------------------
plt.figure(figsize=(12, 5))
plt.plot(example_week["timestamp"], example_week["battery_soc_percent"], label="Battery SoC")

plt.title("Battery State of Charge - Example Week")
plt.xlabel("Timestamp")
plt.ylabel("SoC [%]")
plt.ylim(0, 100)
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(FIG_DIR / "step2_battery_soc_week.png", dpi=300)
plt.show()

print("\nStep 2 completed successfully.")
print("\nBESS KPIs:")
print(kpis)