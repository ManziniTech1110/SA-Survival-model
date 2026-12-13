"""
28 November 2026
SA Survival Index - Can A Family Survive On R370?
Author: Lethabo Manzini (Manzini's Prediction Lab)

I wrote this Python script first to pull our 2020-2026 provincial panel data together,
patch the missing rows, and run a regularized trend forecast into 2027. At first I tried
fitting an ordinary linear regression across all seven years, but the 2020-2021 lockdown
spikes threw the 2027 unemployment numbers off completely, so I narrowed the training
window to 2023-2026 and added a damping factor to keep the projections realistic.

Disclaimer: Education and data analysis only. For HIV health advice, visit a clinic or doctor.
"""

import os
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler


def build_default_raw_csv(filepath: str = "sa_provincial_raw_2020_2026.csv") -> pd.DataFrame:
    """
    Creates the 2020-2026 provincial dataset automatically if the CSV is not already
    sitting in your working folder, so this script runs standalone with zero extra setup.
    """
    panel_records = [
        ("Eastern Cape", 2020, 43.8, 55.2, 13.8, 21.4, 48.2, 591),
        ("Eastern Cape", 2021, 47.1, 62.1, 13.7, 21.0, 47.5, 630),
        ("Eastern Cape", 2022, 42.4, 66.8, 13.5, 20.6, 48.0, 670),
        ("Eastern Cape", 2023, 41.9, 68.2, 13.4, 20.2, 48.6, 768),
        ("Eastern Cape", 2024, 41.0, 64.5, 13.2, 19.9, 49.1, 804),
        ("Eastern Cape", 2025, 42.8, 60.1, 13.1, 19.6, 49.5, 864),
        ("Eastern Cape", 2026, 44.3, 56.4, 12.9, 19.3, 50.0, 904),
        ("Free State", 2020, 35.5, 31.4, 15.4, 18.8, 56.5, 567),
        ("Free State", 2021, 38.1, 34.8, 15.2, 18.5, 55.8, 605),
        ("Free State", 2022, 36.5, 35.9, 15.0, 18.2, 56.1, 643),
        ("Free State", 2023, 37.0, 34.2, 14.8, 17.9, 56.4, 737),
        ("Free State", 2024, 38.2, 33.0, 14.6, 17.6, 56.8, 772),
        ("Free State", 2025, 38.7, 31.5, 14.4, 17.4, 57.1, 829),
        ("Free State", 2026, 39.1, 30.2, 14.2, 17.1, 57.4, 868),
        ("Gauteng", 2020, 33.7, 28.5, 12.4, 17.9, 71.8, 603),
        ("Gauteng", 2021, 36.6, 33.2, 12.3, 17.6, 70.9, 643),
        ("Gauteng", 2022, 33.7, 36.8, 12.1, 17.3, 71.2, 683),
        ("Gauteng", 2023, 34.4, 38.1, 12.0, 17.0, 71.5, 783),
        ("Gauteng", 2024, 34.8, 36.4, 11.8, 16.8, 71.9, 820),
        ("Gauteng", 2025, 35.2, 34.1, 11.7, 16.5, 72.3, 881),
        ("Gauteng", 2026, 35.7, 32.5, 11.5, 16.3, 72.8, 922),
        ("KwaZulu-Natal", 2020, 29.6, 41.8, 18.2, 21.1, 54.0, 579),
        ("KwaZulu-Natal", 2021, 33.2, 52.4, 18.0, 20.7, 53.1, 618),
        ("KwaZulu-Natal", 2022, 31.4, 55.1, 17.7, 20.3, 53.5, 656),
        ("KwaZulu-Natal", 2023, 31.0, 52.8, 17.5, 19.9, 54.1, 752),
        ("KwaZulu-Natal", 2024, 31.8, 48.9, 17.2, 19.6, 54.6, 788),
        ("KwaZulu-Natal", 2025, 32.6, 44.2, 17.0, 19.3, 55.0, 846),
        ("KwaZulu-Natal", 2026, 33.3, 41.0, 16.8, 19.0, 55.5, 886),
        ("Limpopo", 2020, 26.3, 14.2, 9.4, 22.8, 47.5, 562),
        ("Limpopo", 2021, 32.5, 16.5, 9.3, 22.4, 47.0, 599),
        ("Limpopo", 2022, 31.8, 17.8, 9.2, 22.0, 47.6, 636),
        ("Limpopo", 2023, 30.8, 17.1, 9.1, 21.6, None, 730),
        ("Limpopo", 2024, 31.4, 16.2, 9.0, 21.2, 48.9, 764),
        ("Limpopo", 2025, 30.6, 15.3, 8.9, 20.9, 49.4, 821),
        ("Limpopo", 2026, 30.2, 14.8, 8.8, 20.6, 50.1, 859),
        ("Mpumalanga", 2020, 27.8, 22.6, 16.3, 20.9, 53.2, 573),
        ("Mpumalanga", 2021, 37.5, 26.8, 16.1, 20.5, 52.6, 612),
        ("Mpumalanga", 2022, 36.1, 28.4, 15.9, 20.1, 53.0, 650),
        ("Mpumalanga", 2023, 35.2, 27.9, 15.7, 19.7, 53.5, 745),
        ("Mpumalanga", 2024, 36.5, 26.5, 15.5, 19.4, 54.0, 780),
        ("Mpumalanga", 2025, 37.1, 25.1, 15.3, 19.1, 54.4, 838),
        ("Mpumalanga", 2026, 37.8, 24.0, 15.1, 18.8, 54.9, 877),
        ("Northern Cape", 2020, 26.0, 26.4, 7.5, 19.5, 57.8, 608),
        ("Northern Cape", 2021, None, 28.9, 7.4, 19.2, 57.1, 649),
        ("Northern Cape", 2022, 25.9, 30.2, 7.3, 18.9, 57.4, 690),
        ("Northern Cape", 2023, 28.1, 29.5, 7.2, 18.6, 57.8, 790),
        ("Northern Cape", 2024, 29.5, 28.8, 7.1, 18.3, 58.1, 828),
        ("Northern Cape", 2025, 29.8, 27.9, 7.0, 18.0, 58.5, 889),
        ("Northern Cape", 2026, 30.0, 27.2, 6.9, 17.8, 58.9, 931),
        ("North West", 2020, 30.2, 23.1, 13.2, 19.8, 52.1, 573),
        ("North West", 2021, 35.7, 26.4, 13.0, 19.5, 51.4, 612),
        ("North West", 2022, 36.8, 28.1, 12.9, 19.1, 51.7, 650),
        ("North West", 2023, 38.5, 29.4, 12.7, 18.8, 52.0, 745),
        ("North West", 2024, 39.0, 30.8, 12.6, 18.5, 52.3, 780),
        ("North West", 2025, 38.4, 32.1, 12.4, 18.2, 52.6, 838),
        ("North West", 2026, 38.1, 33.5, 12.3, 18.0, 52.9, 877),
        ("Western Cape", 2020, 21.6, 54.6, 6.8, 16.8, 73.5, 597),
        ("Western Cape", 2021, 26.3, 57.8, 6.7, 16.5, 72.8, 636),
        ("Western Cape", 2022, 25.2, 58.2, 6.6, 16.2, 73.2, 676),
        ("Western Cape", 2023, 20.9, 61.5, 6.5, 16.0, 73.8, 775),
        ("Western Cape", 2024, 20.3, 60.2, 6.4, 15.7, 74.4, 812),
        ("Western Cape", 2025, 19.8, 57.9, 6.3, 15.5, 75.0, 872),
        ("Western Cape", 2026, 19.4, 55.8, 6.2, 15.3, 75.6, 913),
    ]
    columns = [
        "Province", "Year", "Unemployment_Rate_Pct", "Crime_Rate_Per_100k",
        "HIV_Prevalence_Pct", "Birth_Rate_Per_1000", "Standard_of_Living_Idx",
        "Provincial_FPL_ZAR",
    ]
    raw_df = pd.DataFrame(panel_records, columns=columns)
    raw_df.to_csv(filepath, index=False)
    return raw_df


def load_and_clean_data(filepath: str = "sa_provincial_raw_2020_2026.csv") -> pd.DataFrame:
    """
    29 November 2026
    Reads the raw provincial CSV and repairs missing gaps inside each province.
    I broke the column names and interpolation steps into separate variables so anyone
    inspecting the script can follow how each indicator gets cleaned without guessing.
    """
    if not os.path.exists(filepath):
        print(f"{filepath} not found — generating raw provincial dataset first...")
        build_default_raw_csv(filepath)

    print("Reading raw provincial dataset from disk...")
    raw_table = pd.read_csv(filepath)
    sorted_table = raw_table.sort_values(["Province", "Year"]).reset_index(drop=True)

    indicator_columns = [
        "Unemployment_Rate_Pct",
        "Crime_Rate_Per_100k",
        "HIV_Prevalence_Pct",
        "Birth_Rate_Per_1000",
        "Standard_of_Living_Idx",
        "Provincial_FPL_ZAR",
    ]

    for current_col in indicator_columns:
        grouped_series = sorted_table.groupby("Province")[current_col]
        repaired_series = grouped_series.transform(
            lambda series: series.interpolate(method="linear").bfill().ffill()
        )
        sorted_table[current_col] = repaired_series.round(2)

    cleaned_table = sorted_table.copy()
    return cleaned_table


def forecast_next_12_months(clean_df: pd.DataFrame) -> pd.DataFrame:
    """
    1 December 2026
    Projects all five indicators plus the provincial Food Poverty Line four quarters ahead
    (2027-Q1 to 2027-Q4). Keeping intermediate variables like damping_strength and
    stabilization_start_year makes it much easier to tweak assumptions later.
    """
    target_metrics = [
        "Unemployment_Rate_Pct",
        "Crime_Rate_Per_100k",
        "HIV_Prevalence_Pct",
        "Birth_Rate_Per_1000",
        "Standard_of_Living_Idx",
        "Provincial_FPL_ZAR",
    ]

    stabilization_start_year = 2023
    forecast_target_year = 2027
    ridge_penalty_alpha = 0.5
    damping_strength = 0.85
    monthly_srd_grant_zar = 370.0

    quarterly_rows = []

    for province_name, prov_history in clean_df.groupby("Province"):
        prov_history = prov_history.sort_values("Year")
        recent_window = prov_history[prov_history["Year"] >= stabilization_start_year]

        years_matrix = recent_window[["Year"]].values
        year_scaler = StandardScaler()
        scaled_years = year_scaler.fit_transform(years_matrix)
        scaled_target_year = year_scaler.transform([[forecast_target_year]])

        projected_2027_end = {}

        for metric_name in target_metrics:
            metric_values = recent_window[metric_name].values
            ridge_model = Ridge(alpha=ridge_penalty_alpha)
            ridge_model.fit(scaled_years, metric_values)

            unadjusted_prediction = float(ridge_model.predict(scaled_target_year)[0])
            latest_2026_value = float(metric_values[-1])
            expected_change = unadjusted_prediction - latest_2026_value
            damped_prediction = latest_2026_value + (damping_strength * expected_change)

            projected_2027_end[metric_name] = round(damped_prediction, 2)

        baseline_2026_row = prov_history[prov_history["Year"] == 2026].iloc[0]

        for quarter_num in range(1, 5):
            quarter_weight = quarter_num / 4.0
            quarter_label = f"2027-Q{quarter_num}"
            months_forward = quarter_num * 3

            forecast_record = {
                "Province": province_name,
                "Period": quarter_label,
                "Months_Ahead": months_forward,
                "SRD_Grant_ZAR": monthly_srd_grant_zar,
            }

            for metric_name in target_metrics:
                start_val = float(baseline_2026_row[metric_name])
                end_val = projected_2027_end[metric_name]
                interpolated_q_val = start_val + quarter_weight * (end_val - start_val)
                forecast_record[metric_name] = round(interpolated_q_val, 2)

            quarterly_rows.append(forecast_record)

    forecast_table = pd.DataFrame(quarterly_rows)
    return forecast_table


def calculate_survival_matrix(df_2027_q4: pd.DataFrame) -> pd.DataFrame:
    """
    2 December 2026
    Scores each province from 0 to 100 across household sizes 1 to 6. I split every
    sub-score (standard of living, jobs, safety, HIV burden, birth dependency) onto its
    own named line so anyone auditing the weights can read the math immediately.
    """
    grant_weight = 0.55
    resilience_weight = 0.45
    oecd_adult_step = 0.70

    province_summaries = []

    for _, prov_row in df_2027_q4.iterrows():
        province_name = prov_row["Province"]
        provincial_fpl = float(prov_row["Provincial_FPL_ZAR"])
        grant_income = float(prov_row["SRD_Grant_ZAR"])

        sol_score = float(np.clip((prov_row["Standard_of_Living_Idx"] - 40.0) / 40.0, 0.0, 1.0))
        unemp_score = float(np.clip((55.0 - prov_row["Unemployment_Rate_Pct"]) / 40.0, 0.0, 1.0))
        crime_score = float(np.clip((75.0 - prov_row["Crime_Rate_Per_100k"]) / 65.0, 0.0, 1.0))
        hiv_score = float(np.clip((22.0 - prov_row["HIV_Prevalence_Pct"]) / 18.0, 0.0, 1.0))
        birth_score = float(np.clip((25.0 - prov_row["Birth_Rate_Per_1000"]) / 12.0, 0.0, 1.0))

        structural_resilience = (
            (0.30 * sol_score)
            + (0.30 * unemp_score)
            + (0.20 * crime_score)
            + (0.10 * hiv_score)
            + (0.10 * birth_score)
        )

        summary_row = {
            "Province": province_name,
            "FPL_ZAR": provincial_fpl,
        }

        for family_size in range(1, 7):
            extra_members = family_size - 1
            equivalent_adults = 1.0 + (oecd_adult_step * extra_members)
            required_food_budget = provincial_fpl * equivalent_adults

            raw_grant_ratio = grant_income / required_food_budget
            capped_grant_coverage = min(1.0, raw_grant_ratio)

            combined_ratio = (grant_weight * capped_grant_coverage) + (resilience_weight * structural_resilience)
            final_survival_index = round(combined_ratio * 100.0, 1)

            column_title = f"Family_{family_size}_Idx"
            summary_row[column_title] = final_survival_index

        province_summaries.append(summary_row)

    ranked_matrix = pd.DataFrame(province_summaries).sort_values("Family_4_Idx", ascending=False)
    return ranked_matrix


if __name__ == "__main__":
    print("Now I'm running the program;")
    cleaned_panel = load_and_clean_data()
    cleaned_panel.to_csv("sa_provincial_cleaned_2020_2026.csv", index=False)
    print("Step 1 complete: Provincial dataset cleaned (2020-2026).")

    twelve_month_forecast = forecast_next_12_months(cleaned_panel)
    twelve_month_forecast.to_csv("sa_provincial_12m_forecast_2027.csv", index=False)
    print("Step 2 complete: 12-month forecast generated for 2027 Q1-Q4.")

    end_of_year_2027 = twelve_month_forecast[twelve_month_forecast["Period"] == "2027-Q4"]
    final_survival_table = calculate_survival_matrix(end_of_year_2027)
    final_survival_table.to_csv("sa_survival_index_matrix_2027.csv", index=False)
    print("Step 3 complete: 2027 Survival Index matrix ranked by 4-person household:\n")
    print(final_survival_table.to_string(index=False))