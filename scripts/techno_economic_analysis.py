import pandas as pd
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

# -----------------------------
# Economic assumptions
# -----------------------------
electricity_purchase_price_eur_kwh = 0.24
export_price_eur_kwh = 0.08

bess_capacity_kwh = 150
bess_capex_eur_per_kwh = 450
bess_fixed_installation_cost_eur = 8000
annual_om_percent_capex = 1.5

project_lifetime_years = 10

# -----------------------------
# Annual energy values
# -----------------------------
grid_import_without_bess_kwh = df["grid_import_kw"].sum()
grid_export_without_bess_kwh = df["grid_export_kw"].sum()

grid_import_with_bess_kwh = df["grid_import_with_bess_kw"].sum()
grid_export_with_bess_kwh = df["grid_export_with_bess_kw"].sum()

battery_discharge_kwh = df["battery_discharge_kw"].sum()
battery_losses_kwh = df["battery_losses_kw"].sum()

# -----------------------------
# Cost without BESS
# -----------------------------
cost_import_without_bess = grid_import_without_bess_kwh * electricity_purchase_price_eur_kwh
revenue_export_without_bess = grid_export_without_bess_kwh * export_price_eur_kwh
net_energy_cost_without_bess = cost_import_without_bess - revenue_export_without_bess

# -----------------------------
# Cost with BESS
# -----------------------------
cost_import_with_bess = grid_import_with_bess_kwh * electricity_purchase_price_eur_kwh
revenue_export_with_bess = grid_export_with_bess_kwh * export_price_eur_kwh
net_energy_cost_with_bess = cost_import_with_bess - revenue_export_with_bess

# -----------------------------
# Savings and investment
# -----------------------------
gross_annual_saving = net_energy_cost_without_bess - net_energy_cost_with_bess

bess_capex = bess_capacity_kwh * bess_capex_eur_per_kwh + bess_fixed_installation_cost_eur
annual_om_cost = bess_capex * annual_om_percent_capex / 100

net_annual_saving = gross_annual_saving - annual_om_cost

if net_annual_saving > 0:
    simple_payback_years = bess_capex / net_annual_saving
else:
    simple_payback_years = None

lifetime_net_benefit = net_annual_saving * project_lifetime_years - bess_capex

# -----------------------------
# KPI table
# -----------------------------
economic_kpis = pd.DataFrame({
    "KPI": [
        "Electricity purchase price",
        "Export price",
        "Grid import without BESS",
        "Grid import with BESS",
        "Grid export without BESS",
        "Grid export with BESS",
        "Net annual energy cost without BESS",
        "Net annual energy cost with BESS",
        "Gross annual saving",
        "BESS CAPEX",
        "Annual O&M cost",
        "Net annual saving",
        "Simple payback period",
        "Project lifetime",
        "Lifetime net benefit"
    ],
    "Value": [
        electricity_purchase_price_eur_kwh,
        export_price_eur_kwh,
        round(grid_import_without_bess_kwh, 2),
        round(grid_import_with_bess_kwh, 2),
        round(grid_export_without_bess_kwh, 2),
        round(grid_export_with_bess_kwh, 2),
        round(net_energy_cost_without_bess, 2),
        round(net_energy_cost_with_bess, 2),
        round(gross_annual_saving, 2),
        round(bess_capex, 2),
        round(annual_om_cost, 2),
        round(net_annual_saving, 2),
        round(simple_payback_years, 2) if simple_payback_years else "Not profitable",
        project_lifetime_years,
        round(lifetime_net_benefit, 2)
    ],
    "Unit": [
        "EUR/kWh",
        "EUR/kWh",
        "kWh/year",
        "kWh/year",
        "kWh/year",
        "kWh/year",
        "EUR/year",
        "EUR/year",
        "EUR/year",
        "EUR",
        "EUR/year",
        "EUR/year",
        "years",
        "years",
        "EUR"
    ]
})

# -----------------------------
# Save results
# -----------------------------
economic_kpis.to_excel(PROCESSED_DIR / "step3_techno_economic_kpis.xlsx", index=False)

# -----------------------------
# Plot cost comparison
# -----------------------------
cost_comparison = pd.DataFrame({
    "Scenario": ["Without BESS", "With BESS"],
    "Net annual energy cost EUR": [
        net_energy_cost_without_bess,
        net_energy_cost_with_bess
    ]
})

plt.figure(figsize=(8, 5))
plt.bar(
    cost_comparison["Scenario"],
    cost_comparison["Net annual energy cost EUR"]
)

plt.title("Annual Energy Cost Comparison")
plt.ylabel("EUR/year")
plt.tight_layout()
plt.savefig(FIG_DIR / "step3_annual_energy_cost_comparison.png", dpi=300)
plt.show()

# -----------------------------
# Plot import/export comparison
# -----------------------------
energy_comparison = pd.DataFrame({
    "Metric": [
        "Import without BESS",
        "Import with BESS",
        "Export without BESS",
        "Export with BESS"
    ],
    "Energy kWh/year": [
        grid_import_without_bess_kwh,
        grid_import_with_bess_kwh,
        grid_export_without_bess_kwh,
        grid_export_with_bess_kwh
    ]
})

plt.figure(figsize=(9, 5))
plt.bar(
    energy_comparison["Metric"],
    energy_comparison["Energy kWh/year"]
)

plt.title("Grid Import and Export Comparison")
plt.ylabel("kWh/year")
plt.xticks(rotation=20)
plt.tight_layout()
plt.savefig(FIG_DIR / "step3_grid_import_export_comparison.png", dpi=300)
plt.show()

# -----------------------------
# Create short text report
# -----------------------------
report_text = f"""
PV-BESS Techno-Economic Evaluation - Step 3

Economic assumptions:
- Electricity purchase price: {electricity_purchase_price_eur_kwh} EUR/kWh
- Export price: {export_price_eur_kwh} EUR/kWh
- BESS capacity: {bess_capacity_kwh} kWh
- BESS CAPEX: {bess_capex:.2f} EUR
- Annual O&M cost: {annual_om_cost:.2f} EUR/year

Main results:
- Net annual energy cost without BESS: {net_energy_cost_without_bess:.2f} EUR/year
- Net annual energy cost with BESS: {net_energy_cost_with_bess:.2f} EUR/year
- Gross annual saving: {gross_annual_saving:.2f} EUR/year
- Net annual saving after O&M: {net_annual_saving:.2f} EUR/year
- Simple payback period: {round(simple_payback_years, 2) if simple_payback_years else "Not profitable"} years
- Lifetime net benefit over {project_lifetime_years} years: {lifetime_net_benefit:.2f} EUR

Technical interpretation:
The BESS reduces grid import by storing surplus PV generation and using it later when the load is higher than PV production.
However, the economic value depends strongly on the difference between electricity purchase price and export price, battery CAPEX,
battery utilisation, efficiency losses, and annual O&M cost.

Conclusion:
The BESS is technically useful if it increases self-consumption and reduces grid import.
It is economically attractive only if the annual net saving is high enough to recover the investment within an acceptable payback period.
"""

with open(REPORT_DIR / "step3_techno_economic_report.txt", "w", encoding="utf-8") as f:
    f.write(report_text)

print("\nStep 3 completed successfully.")
print("\nTechno-economic KPIs:")
print(economic_kpis)