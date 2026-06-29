import pandas as pd
from pathlib import Path
from datetime import datetime

# -----------------------------
# Project paths
# -----------------------------
BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
FIG_DIR = BASE_DIR / "output" / "figures"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# -----------------------------
# Input files
# -----------------------------
step2_kpi_file = PROCESSED_DIR / "step2_bess_kpis.xlsx"
step3_kpi_file = PROCESSED_DIR / "step3_techno_economic_kpis.xlsx"
step4_anomaly_file = PROCESSED_DIR / "step4_abnormal_days_for_maintenance.xlsx"

required_files = [
    step2_kpi_file,
    step3_kpi_file,
    step4_anomaly_file
]

for file in required_files:
    if not file.exists():
        raise FileNotFoundError(
            f"Missing file: {file}\n"
            "Please make sure Steps 2, 3 and 4 are completed."
        )

# -----------------------------
# Load KPI files
# -----------------------------
bess_kpis = pd.read_excel(step2_kpi_file)
economic_kpis = pd.read_excel(step3_kpi_file)
abnormal_days = pd.read_excel(step4_anomaly_file)

def get_kpi(df, name):
    row = df[df["KPI"] == name]
    if row.empty:
        return "N/A"
    value = row.iloc[0]["Value"]
    unit = row.iloc[0]["Unit"]
    return f"{value} {unit}"

# -----------------------------
# Extract key values
# -----------------------------
bess_capacity = get_kpi(bess_kpis, "BESS capacity")
bess_power = get_kpi(bess_kpis, "BESS power")

annual_pv_generation = get_kpi(bess_kpis, "Annual PV generation")
annual_load = get_kpi(bess_kpis, "Annual load demand")

grid_import_without = get_kpi(bess_kpis, "Grid import without BESS")
grid_import_with = get_kpi(bess_kpis, "Grid import with BESS")
grid_import_reduction = get_kpi(bess_kpis, "Grid import reduction")

grid_export_without = get_kpi(bess_kpis, "Grid export without BESS")
grid_export_with = get_kpi(bess_kpis, "Grid export with BESS")
grid_export_reduction = get_kpi(bess_kpis, "Grid export reduction")

self_consumption_without = get_kpi(bess_kpis, "Self-consumption without BESS")
self_consumption_with = get_kpi(bess_kpis, "Self-consumption with BESS")

self_sufficiency_without = get_kpi(bess_kpis, "Self-sufficiency without BESS")
self_sufficiency_with = get_kpi(bess_kpis, "Self-sufficiency with BESS")

equivalent_cycles = get_kpi(bess_kpis, "Equivalent full cycles")

net_cost_without = get_kpi(economic_kpis, "Net annual energy cost without BESS")
net_cost_with = get_kpi(economic_kpis, "Net annual energy cost with BESS")
gross_saving = get_kpi(economic_kpis, "Gross annual saving")
bess_capex = get_kpi(economic_kpis, "BESS CAPEX")
annual_om = get_kpi(economic_kpis, "Annual O&M cost")
net_saving = get_kpi(economic_kpis, "Net annual saving")
payback = get_kpi(economic_kpis, "Simple payback period")
lifetime_benefit = get_kpi(economic_kpis, "Lifetime net benefit")

total_abnormal_days = len(abnormal_days)

if total_abnormal_days > 0:
    high_priority_days = abnormal_days[
        abnormal_days["maintenance_priority"].astype(str).str.contains("High", case=False, na=False)
    ]
    high_priority_count = len(high_priority_days)
else:
    high_priority_count = 0

# -----------------------------
# Generate Markdown report
# -----------------------------
report = f"""
# PV-BESS Energy Performance, Simulation and Maintenance Analysis

**Candidate:** Punit Kumar  
**Project type:** Short technical portfolio project  
**Tools used:** Python, Pandas, NumPy, Matplotlib, Excel  
**Generated on:** {datetime.now().strftime("%Y-%m-%d %H:%M")}

---

## 1. Project Objective

The objective of this mini-project is to demonstrate practical expertise in:

- renewable energy system analysis
- photovoltaic generation and load profile modelling
- integration between PV and Battery Energy Storage System
- Python-based energy simulation
- techno-economic evaluation
- data-driven maintenance and anomaly detection

The project simulates a photovoltaic system connected to an electrical load and evaluates the technical and economic impact of adding a BESS.

---

## 2. Step 1 — Baseline PV and Load Analysis

In the first step, an hourly dataset was created for one full year.

The dataset includes:

- timestamp
- solar irradiance
- ambient temperature
- PV generation
- electrical load
- grid import
- grid export
- direct PV self-consumption

This baseline is important because a BESS should not be proposed before understanding the system without storage.

**Key baseline idea:**  
When PV generation is higher than load, surplus energy is exported to the grid.  
When load is higher than PV generation, electricity is imported from the grid.

---

## 3. Step 2 — BESS Simulation

A BESS was added to the PV-load system.

**BESS technical assumptions:**

- BESS capacity: {bess_capacity}
- BESS power: {bess_power}
- SoC minimum and maximum limits included
- Round-trip efficiency included
- Hourly charge and discharge logic implemented

The battery charges when PV generation is higher than load and discharges when load is higher than PV generation.

### Main technical results

| KPI | Result |
|---|---:|
| Annual PV generation | {annual_pv_generation} |
| Annual load demand | {annual_load} |
| Grid import without BESS | {grid_import_without} |
| Grid import with BESS | {grid_import_with} |
| Grid import reduction | {grid_import_reduction} |
| Grid export without BESS | {grid_export_without} |
| Grid export with BESS | {grid_export_with} |
| Grid export reduction | {grid_export_reduction} |
| Self-consumption without BESS | {self_consumption_without} |
| Self-consumption with BESS | {self_consumption_with} |
| Self-sufficiency without BESS | {self_sufficiency_without} |
| Self-sufficiency with BESS | {self_sufficiency_with} |
| Equivalent full cycles | {equivalent_cycles} |

### Technical interpretation

The BESS improves the use of locally generated photovoltaic energy by storing surplus PV production and supplying part of the load during deficit periods.

However, the value of the battery depends on correct sizing, energy prices, cycle frequency, efficiency losses and control strategy.

---

## 4. Step 3 — Techno-Economic Evaluation

The economic analysis compares the annual energy cost without and with BESS.

The analysis considers:

- electricity purchase price
- export price
- BESS CAPEX
- installation cost
- annual O&M cost
- annual savings
- simple payback period

### Main economic results

| KPI | Result |
|---|---:|
| Net annual energy cost without BESS | {net_cost_without} |
| Net annual energy cost with BESS | {net_cost_with} |
| Gross annual saving | {gross_saving} |
| BESS CAPEX | {bess_capex} |
| Annual O&M cost | {annual_om} |
| Net annual saving | {net_saving} |
| Simple payback period | {payback} |
| Lifetime net benefit | {lifetime_benefit} |

### Economic interpretation

The BESS is technically useful because it reduces grid import and increases PV self-consumption.

From an economic perspective, the investment is attractive only if the annual net saving is sufficient to recover the CAPEX within an acceptable period.

A complete investment study should also include NPV, IRR, battery degradation, incentives, variable electricity prices and financing assumptions.

---

## 5. Step 4 — Maintenance-Oriented Anomaly Detection

The project also includes a data-driven maintenance analysis.

The analysis detects:

- PV underperformance during high irradiance periods
- sudden PV generation drops
- grid import spikes
- BESS not charging during PV surplus
- BESS not discharging during load deficit
- SoC remaining near maximum or minimum for many hours

### Maintenance results

| KPI | Result |
|---|---:|
| Total abnormal days detected | {total_abnormal_days} |
| High-priority PV investigation days | {high_priority_count} |

### Maintenance interpretation

PV underperformance during high irradiance may indicate:

- soiling
- inverter fault
- string mismatch
- shading
- curtailment
- sensor issue
- incorrect system configuration

Battery SoC patterns help identify whether the BESS is correctly sized and whether the EMS logic is effective.

---

## 6. Final Technical Conclusion

This project shows a complete mini workflow for PV-BESS analysis:

1. Build a baseline PV-load energy balance.
2. Simulate BESS operation with SoC, efficiency and technical limits.
3. Evaluate the economic impact of the storage system.
4. Detect anomalies for maintenance-oriented decision-making.
5. Communicate results through KPIs, charts and technical interpretation.

The project demonstrates the ability to connect energy engineering, Python-based analysis, system simulation, storage integration and practical maintenance support.

---

## 7. Interview Explanation in Italian

Ho sviluppato un mini-progetto tecnico su un sistema fotovoltaico con accumulo.  
Prima ho creato una baseline oraria senza batteria, calcolando produzione PV, carico, autoconsumo diretto, import ed export dalla rete.

Nel secondo step ho aggiunto una batteria con capacità, potenza, efficienza e limiti di SoC. Il modello carica la batteria quando c’è surplus fotovoltaico e la scarica quando il carico è superiore alla produzione.

Nel terzo step ho fatto una valutazione tecnico-economica, confrontando il costo annuale dell’energia senza e con BESS, includendo CAPEX, O&M, risparmio netto e payback.

Infine ho aggiunto una parte di manutenzione data-driven, identificando sottoperformance PV, possibili problemi inverter, picchi di import e comportamenti anomali del SoC.

Per me il valore del progetto è che non si limita alla simulazione. Mostra tutto il processo: dati, modello, KPI, economia, manutenzione e decisione tecnica.

---

## 8. Suggested Figures to Present

The following figures were generated during the project:

1. `step1_baseline_pv_load_profile.png`  
   Baseline PV generation, load, grid import and export.

2. `step2_pv_bess_operation_week.png`  
   PV-BESS operation during an example week.

3. `step2_battery_soc_week.png`  
   Battery State of Charge profile.

4. `step3_annual_energy_cost_comparison.png`  
   Annual cost comparison without and with BESS.

5. `step3_grid_import_export_comparison.png`  
   Grid import/export comparison.

6. `step4_pv_underperformance_detection.png`  
   PV underperformance detection.

7. `step4_midday_pv_drop_detection.png`  
   Possible inverter trip detection.

8. `step4_daily_pv_performance_ratio.png`  
   Daily PV performance ratio for maintenance review.

---

## 9. Final Portfolio Statement

This mini-project demonstrates my ability to analyse renewable energy systems using data and simulation tools.

It is directly relevant to roles involving photovoltaic systems, BESS integration, energy modelling, Python-based analysis, techno-economic evaluation and maintenance-oriented performance monitoring.

"""

# -----------------------------
# Save Markdown report
# -----------------------------
report_file = REPORT_DIR / "final_pv_bess_project_report.md"

with open(report_file, "w", encoding="utf-8") as f:
    f.write(report)

# -----------------------------
# Also save a short interview pitch
# -----------------------------
pitch = """
INTERVIEW PITCH - ITALIAN B1-B2

Ho preparato un mini-progetto tecnico per dimostrare le mie competenze su fotovoltaico, accumulo, simulazione energetica e analisi dati.

Il progetto parte da una baseline oraria PV-load senza batteria. Poi aggiunge un BESS con capacità, potenza, efficienza e limiti di SoC. Ho simulato carica e scarica ora per ora, calcolando import/export da rete, autoconsumo, autosufficienza e cicli equivalenti.

Dopo la simulazione tecnica, ho fatto una valutazione economica con costo energia, prezzo di export, CAPEX, O&M, risparmio netto e payback.

Infine ho aggiunto una parte di manutenzione data-driven, dove identifico sottoperformance fotovoltaica, possibili problemi inverter, picchi di import e comportamento anomalo della batteria.

Questo progetto mostra il mio modo di lavorare: parto dai dati, costruisco un modello semplice ma chiaro, controllo i KPI, valuto l’impatto economico e trasformo i risultati in decisioni tecniche.
"""

with open(REPORT_DIR / "interview_pitch_italian.txt", "w", encoding="utf-8") as f:
    f.write(pitch)

print("\nStep 5 completed successfully.")
print(f"\nFinal report created: {report_file}")
print("Interview pitch created: reports/interview_pitch_italian.txt")