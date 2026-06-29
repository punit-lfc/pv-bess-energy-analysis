
# PV-BESS Energy Performance, Simulation and Maintenance Analysis

**Candidate:** Punit Kumar  
**Project type:** Short technical portfolio project  
**Tools used:** Python, Pandas, NumPy, Matplotlib, Excel  
**Generated on:** 2026-06-29 23:58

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

- BESS capacity: 150.0 kWh
- BESS power: 60.0 kW
- SoC minimum and maximum limits included
- Round-trip efficiency included
- Hourly charge and discharge logic implemented

The battery charges when PV generation is higher than load and discharges when load is higher than PV generation.

### Main technical results

| KPI | Result |
|---|---:|
| Annual PV generation | 105.37 MWh/year |
| Annual load demand | 338.23 MWh/year |
| Grid import without BESS | 241.01 MWh/year |
| Grid import with BESS | 233.61 MWh/year |
| Grid import reduction | 3.07 % |
| Grid export without BESS | 8.15 MWh/year |
| Grid export with BESS | 0.0 MWh/year |
| Grid export reduction | 100.0 % |
| Self-consumption without BESS | 92.26 % |
| Self-consumption with BESS | 100.0 % |
| Self-sufficiency without BESS | 28.74 % |
| Self-sufficiency with BESS | 30.93 % |
| Equivalent full cycles | 49.3 cycles/year |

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
| Net annual energy cost without BESS | 57189.69 EUR/year |
| Net annual energy cost with BESS | 56067.36 EUR/year |
| Gross annual saving | 1122.34 EUR/year |
| BESS CAPEX | 75500 EUR |
| Annual O&M cost | 1132.5 EUR/year |
| Net annual saving | -10.16 EUR/year |
| Simple payback period | Not profitable years |
| Lifetime net benefit | -75601.65 EUR |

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
| Total abnormal days detected | 365 |
| High-priority PV investigation days | 4 |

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

