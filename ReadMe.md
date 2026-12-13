# SA Survival Model: Can a South African Family Survive on Social Grant?

**Author:** Lethabo Manzini (Manzini's Prediction Lab)

**Contact:** [manzinile06@gmail.com](mailto:manzinile06@gmail.com)

## Table of Contents

* [Overview](#overview)
* [Features](#features)
* [System Architecture](#system-architecture)
* [Vulnerability Classification](#vulnerability-classification)
* [Tabs & Panels](#tabs--panels)
* [How It Works](#how-it-works)
* [Project Structure](#project-structure)
* [Requirements](#requirements)
* [Running the Application](#running-the-application)
* [Team](#team)

## Overview

If you look at South Africa's social grant debate from a distance, it is easy to get lost in abstract percentages. Up close, the math is blunt: the **SASSA Social Relief of Distress (SRD) grant sits at R370 a month**, while **Statistics South Africa's Food Poverty Line (FPL)** (the bare-minimum monthly rand amount one adult needs just to buy enough calories to avoid starvation, before rent, electricity, transport, or school shoes) will sit between **R887 and R962** per adult across the nine provinces by 2027.

Most households do not consist of one isolated adult. When R370 has to stretch across a mother, a grandmother, and two children, how far does that money actually go, and how differently does that shock hit **Western Cape** versus **Eastern Cape** or **Limpopo**?

The **SA Survival Index** answers that question using actual provincial indicators rather than guesswork. Instead of leaving the findings locked inside a single script, the exact same analytical pipeline is implemented across **Python**, **R**, **Microsoft Excel**, and a **100% offline HTML/JavaScript simulation** so reviewers can audit the numbers, test different grant combinations, and verify every step independently.

## Features

* **Cross-Language Reproducibility:** Identical data cleaning, 12-month forecasting, and scoring logic verified across Python, R, Excel, and JavaScript.
* **Self-Healing Data Pipelines:** Both the Python and R scripts detect missing input files and automatically generate the 63-row 2020-2026 provincial dataset before interpolating gaps.
* **100% Offline Web Simulation:** Built with self-contained local CSS, an inline vector brand badge (**ManDATA TECHzini**), and hand-coded `<canvas>` and `<svg>` visuals that run with zero internet access.
* **Live Grant Stress-Testing:** Supports real-time switching across all 9 provinces, household sizes (`1` to `6`), and monthly grant presets (`R370` SRD Only, `R950` SRD + Child Support Grant, and `R2,400` Old Age Grant).
* **Dynamic Policy Workbook:** Includes an Excel dashboard wired with native formulas, conditional color scales, and embedded comparison charts.

## System Architecture

The system follows a shared-data architecture where the Python and R engines process the 2020-2026 historical panel into standardized CSV outputs, which feed both the interactive Excel workbook and the offline four-stage web simulation:

```text
+----------------------------------------------------------------------------------+
| <<system>> SA-Survival-Index                                                     |
|   + README.md                                                                    |
|   + index.html  <<artifact:4-Stage Web Simulation>>                     |
+----------------------------------------------------------------------------------+
          |                               |                               |
          | <<reads/generates>>           | <<verifies>>                  | <<builds>>
          v                               v                               v
+---------------------------+   +---------------------------+   +---------------------------+
| <<package>> python/       |   | <<package>> r/            |   | <<package>> excel/        |
+---------------------------+   +---------------------------+   +---------------------------+
| + sa_survival_index_      |   | + sa_survival_index_      |   | + SA_Survival_Index_      |
|   model.py                |   |   model.R                 |   |   Model.xlsx              |
| + build_sa_survival_      |   |                           |   |   <<workbook: live        |
|   excel.py                |   |                           |   |     formulas & charts>>   |
+---------------------------+   +---------------------------+   +---------------------------+
          |                               |                               ^
          | <<writes CSVs>>               | <<writes CSVs>>               | <<populates>>
          +---------------+---------------+-------------------------------+
                          |
                          v
+----------------------------------------------------------------------------------+
| <<datastore>> data/                                                              |
+----------------------------------------------------------------------------------+
| + sa_provincial_raw_2020_2026.csv        : 63 raw rows (with 2 reporting gaps)   |
| + sa_provincial_cleaned_2020_2026.csv    : 63 interpolated rows (2020-2026)      |
| + sa_provincial_12m_forecast_2027.csv    : 36 quarterly rows (2027-Q1..Q4)       |
| + sa_survival_index_matrix_2027.csv      : 9x6 ranked provincial survival matrix |
+----------------------------------------------------------------------------------+
```

## Vulnerability Classification

Each household scenario is scored on a `0` to `100` scale and classified into one of three socio-economic vulnerability tiers based on its **SA Survival Index**:

| Index Range | Classification Tier | Policy & Household Interpretation |
| :--- | :--- | :--- |
| **0.0 to 34.9** | **Critical Survival Crisis** | Monthly grant covers less than a quarter of basic adult-equivalent food costs in a high-stress provincial environment (example: 4-person Eastern Cape family on R370 scores `21.5`). |
| **35.0 to 49.9** | **Severe Food Deficit** | Stronger provincial infrastructure or smaller household size cushions the shock, but grant income still leaves a substantial monthly nutrition shortfall (example: 4-person Western Cape family on R370 scores `41.7`). |
| **50.0 to 100.0** | **Baseline Threshold Met** | Combined grant stacking and provincial structural resilience bring the household close to or above the minimum calorie threshold (example: 4-person Eastern Cape family supported by a R2,400 Old Age Grant scores `60.0`). |

### 2027-Q4 Provincial Classification Summary (4-Person Family on R370)

| Rank | Province | Unemp | Crime (/100k) | HIV | Birth (/1k) | SoL | 2027 FPL | 4-Person Food Cost | Monthly Deficit | 4-Person Index | Classification Tier |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **#1** | Western Cape | 19.0% | 54.4 | 6.1% | 15.1 | 76.1 | R943.03 | R2,923 | -R2,553 | **41.7** | Severe Food Deficit |
| **#2** | Gauteng | 36.1% | 30.8 | 11.4% | 16.1 | 73.2 | R952.36 | R2,952 | -R2,582 | **36.5** | Severe Food Deficit |
| **#3** | Northern Cape | 30.5% | 26.5 | 6.8% | 17.6 | 59.2 | R961.65 | R2,981 | -R2,611 | **34.8** | Critical Survival Crisis |
| **#4** | Limpopo | 30.0% | 14.2 | 8.7% | 20.3 | 50.8 | R887.19 | R2,750 | -R2,380 | **32.8** | Critical Survival Crisis |
| **#5** | Free State | 39.7% | 29.1 | 14.0% | 16.9 | 57.7 | R896.48 | R2,779 | -R2,409 | **29.8** | Critical Survival Crisis |
| **#6** | Mpumalanga | 38.5% | 22.9 | 14.9% | 18.5 | 55.3 | R905.81 | R2,808 | -R2,438 | **29.3** | Critical Survival Crisis |
| **#7** | KwaZulu-Natal | 34.0% | 37.6 | 16.6% | 18.7 | 55.9 | R915.09 | R2,837 | -R2,467 | **28.4** | Critical Survival Crisis |
| **#8** | North West | 38.0% | 34.7 | 12.2% | 17.8 | 53.2 | R905.81 | R2,808 | -R2,438 | **28.1** | Critical Survival Crisis |
| **#9** | Eastern Cape | 44.9% | 53.4 | 12.8% | 19.0 | 50.4 | R933.75 | R2,895 | -R2,525 | **21.5** | Critical Survival Crisis |

## Tabs & Panels

### Interactive Web Simulation (`index.html`)

* **Intro & Main Menu Overlay:** Opens with a particle intro transitioning into the **ManDATA TECHzini** landing menu with quick entry and replay controls.
* **Stage 1 Panel (Provincial Data Audit & Cleaning):** Displays the 63-row 2020-2026 provincial dataset and repairs the two `NaN` reporting gaps in Northern Cape (2021) and Limpopo (2023) on click.
* **Stage 2 Panel (12-Month Predictive Pipeline):** Visualizes the four-step Ridge forecast workflow alongside an interactive SVG pie chart breaking down each province's 2027-Q4 indicator shares.
* **Stage 3 Panel (Household Stress-Test & Live Results):** Pairs interactive controls (Province selector, `1-6` Family Size buttons, and `R370-R3,500` Grant slider/presets) with a live radial Survival Index gauge, monthly food deficit readout, and 5-indicator stressor bars.
* **Stage 4 Panel (National Provincial Leaderboard):** Ranks all nine provinces from `#1` to `#9` under the active household parameters and lists official 2020-2026 calibration sources.

### Microsoft Excel Workbook (`SA_Survival_Index_Model.xlsx`)

* **`Survival_Dashboard` Tab:** Contains editable yellow parameter cells (`B5` Monthly Grant, `E5` OECD Scale Step, `H5` Grant Weight, `K5` Resilience Weight), live provincial formula columns for family sizes `1-6`, color-scale conditional formatting, and a clustered column chart.
* **`Historical_2020_2026` Tab:** Stores the complete 63-row cleaned provincial panel dataset.
* **`Forecast_12M_2027` Tab:** Stores all 36 quarterly forecast rows (`2027-Q1` through `2027-Q4`).

## How It Works

1. **Data Ingestion & Linear Interpolation:** The pipeline ingests 63 provincial observations (9 provinces across 2020-2026) calibrated to **Stats SA QLFS (`P0211`)**, **SAPS Crime Statistics**, the **Thembisa HIV Model**, **Stats SA MYPE (`P0302`)**, and **Stats SA National Food Poverty Lines**. Missing values (`Northern Cape 2021 Unemployment` and `Limpopo 2023 Standard of Living`) are filled using the midpoint of adjacent years (`29.0%` and `48.8`).
2. **Damped 2023-2026 Trend Forecasting:** To prevent 2020-2021 pandemic lockdown spikes from distorting 2027 projections, regression models train on the post-lockdown stabilization window (`2023-2026`) using Ridge regularization (`alpha = 0.5`) and apply a `0.85` damping factor:

```text
2027 Forecast = 2026 Value + 0.85 * (Raw 2027 Trend Estimate - 2026 Value)
```

3. **OECD Household Equivalence Scaling:** Larger households share food purchases, so monthly required food spend scales using an OECD-modified equivalence step of `0.70` per additional member:

```text
Equivalent Adults = 1 + 0.70 * (Family Size - 1)
Monthly Food Budget = Provincial Food Poverty Line * Equivalent Adults
```

4. **Composite Survival Index Calculation:** Each province's **Structural Resilience** (`0.0` to `1.0`) is weighted across Standard of Living (`30%`), Employment (`30%`), Public Safety (`20%`), HIV Burden (`10%`), and Birth Dependency (`10%`), then combined with capped grant food coverage (`55%` grant weight, `45%` resilience weight):

```text
Grant Coverage = min(1.0, Monthly Grant / Monthly Food Budget)
Survival Index = 100 * (0.55 * Grant Coverage + 0.45 * Structural Resilience)
```

## Project Structure

```text
SA-Survival-Index/
├── README.md                                  # Project documentation
├── index.html                                 # Offline 4-stage interactive web simulation
├── python/
│   ├── sa_survival_index_model.py             # Python cleaning, Ridge forecast & ranking pipeline
│   └── build_sa_survival_excel.py             # Standalone Excel workbook builder
├── r/
│   └── sa_survival_index_model.R              # R tidyverse verification & forecasting script
├── excel/
│   └── SA_Survival_Index_Model.xlsx           # Interactive Excel dashboard with live formulas
└── data/
    ├── sa_provincial_raw_2020_2026.csv        # Raw 2020-2026 provincial dataset
    ├── sa_provincial_cleaned_2020_2026.csv    # Cleaned 63-row provincial dataset
    ├── sa_provincial_12m_forecast_2027.csv    # Quarterly 2027 forecast (2027-Q1 to 2027-Q4)
    └── sa_survival_index_matrix_2027.csv      # Final 2027 Survival Index matrix (family sizes 1-6)
```

## Requirements

* **Web Simulation:** Any modern browser (Chrome, Edge, Firefox, or Safari). Works offline with zero external dependencies.
* **Python Pipeline & Excel Builder:** Python `3.9+` with `pandas`, `numpy`, `scikit-learn`, and `openpyxl`.
* **R Verification Script:** R `4.1
