\# PV-BESS Energy Performance, Simulation and Maintenance Analysis



\## Project Overview



This project demonstrates a practical workflow for analysing a photovoltaic system integrated with a Battery Energy Storage System.



The objective is to evaluate how a BESS affects:



\- PV self-consumption

\- grid import

\- grid export

\- battery State of Charge

\- annual energy cost

\- simple payback period

\- maintenance-oriented anomaly detection



The project was developed as a short technical portfolio project for roles related to renewable energy systems, energy simulation, BESS integration, Python-based energy analysis and maintenance support.



\---



\## Tools Used



\- Python

\- Pandas

\- NumPy

\- Matplotlib

\- Excel

\- Markdown reporting



\---



\## Project Workflow



\### Step 1 — Baseline PV-load analysis



An hourly synthetic dataset was created for one year, including:



\- solar irradiance

\- ambient temperature

\- PV generation

\- load demand

\- grid import

\- grid export

\- direct self-consumption



This step creates the baseline case without storage.



\---



\### Step 2 — BESS simulation



A Battery Energy Storage System was added to the model.



The BESS logic includes:



\- charging during PV surplus

\- discharging during load deficit

\- minimum and maximum SoC limits

\- power limit

\- round-trip efficiency

\- hourly SoC calculation



Main KPIs include:



\- grid import reduction

\- grid export reduction

\- self-consumption improvement

\- self-sufficiency improvement

\- equivalent full cycles



\---



\### Step 3 — Techno-economic evaluation



The project compares the annual energy cost without and with BESS.



The analysis includes:



\- electricity purchase price

\- export price

\- BESS CAPEX

\- installation cost

\- annual O\&M cost

\- net annual saving

\- simple payback period



\---



\### Step 4 — Maintenance-oriented anomaly detection



The project detects operational anomalies such as:



\- PV underperformance

\- possible inverter trip

\- grid import spikes

\- BESS not charging during PV surplus

\- BESS not discharging during load deficit

\- SoC remaining near full or near minimum



This supports data-driven maintenance decisions.



\---



\### Step 5 — Final report



A final technical report is generated in Markdown format, summarising:



\- project objective

\- technical assumptions

\- main KPIs

\- economic interpretation

\- maintenance interpretation

\- interview-ready explanation



\---



\## Key Outputs



Generated files include:



```text

data/processed/step2\_bess\_kpis.xlsx

data/processed/step3\_techno\_economic\_kpis.xlsx

data/processed/step4\_daily\_maintenance\_summary.xlsx

data/processed/step4\_abnormal\_days\_for\_maintenance.xlsx



output/figures/step1\_baseline\_pv\_load\_profile.png

output/figures/step2\_pv\_bess\_operation\_week.png

output/figures/step2\_battery\_soc\_week.png

output/figures/step3\_annual\_energy\_cost\_comparison.png

output/figures/step4\_pv\_underperformance\_detection.png

output/figures/step4\_midday\_pv\_drop\_detection.png



reports/final\_pv\_bess\_project\_report.md

reports/interview\_pitch\_italian.txt

