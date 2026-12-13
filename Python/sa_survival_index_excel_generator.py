"""
5 December 2026
SA Survival Index - Standalone Interactive Excel Workbook Generator
Author: Lethabo Manzini (Manzini's Prediction Lab)

Wrote this self-contained openpyxl builder so policy reviewers who prefer Excel over
Python or R can open SA_Survival_Index_Model.xlsx, edit the yellow parameter cells
(B5 for Monthly Grant, E5 for OECD Scale Step, H5/K5 for weights), and watch all
nine provinces recalculate live with native Excel formulas.

Disclaimer: Education and data analysis only. For HIV health advice, visit a clinic or doctor.
"""

import os
import pandas as pd
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.chart import BarChart, Reference


def generate_raw_panel_data() -> pd.DataFrame:
    """
    Returns the 2020-2026 South African provincial panel dataset directly in memory
    so this script builds the Excel file without depending on any external .py modules.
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
    return pd.DataFrame(panel_records, columns=columns)


def prepare_cleaned_and_forecast_tables():
    """
    Cleans the 2020-2026 provincial panel and generates the 2027 Q1-Q4 damped Ridge
    projections needed to populate the three Excel tabs.
    """
    raw_df = (
        pd.read_csv("sa_provincial_raw_2020_2026.csv")
        if os.path.exists("sa_provincial_raw_2020_2026.csv")
        else generate_raw_panel_data()
    )

    cleaned_df = raw_df.sort_values(["Province", "Year"]).reset_index(drop=True)
    cols = [
        "Unemployment_Rate_Pct", "Crime_Rate_Per_100k", "HIV_Prevalence_Pct",
        "Birth_Rate_Per_1000", "Standard_of_Living_Idx", "Provincial_FPL_ZAR"
    ]
    for col in cols:
        cleaned_df[col] = (
            cleaned_df.groupby("Province")[col]
            .transform(lambda s: s.interpolate(method="linear").bfill().ffill())
            .round(2)
        )

    quarterly_rows = []
    for prov, group in cleaned_df.groupby("Province"):
        group = group.sort_values("Year")
        recent = group[group["Year"] >= 2023]
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(recent[["Year"]].values)
        X_2027 = scaler.transform([[2027]])

        pred_2027 = {}
        for col in cols:
            model = Ridge(alpha=0.5).fit(X_scaled, recent[col].values)
            raw_p = float(model.predict(X_2027)[0])
            last_v = float(recent[col].values[-1])
            pred_2027[col] = round(last_v + 0.85 * (raw_p - last_v), 2)

        base_2026 = group[group["Year"] == 2026].iloc[0]
        for q in range(1, 5):
            w = q / 4.0
            row = {"Province": prov, "Period": f"2027-Q{q}", "Months_Ahead": q * 3, "SRD_Grant_ZAR": 370.0}
            for col in cols:
                row[col] = round(float(base_2026[col]) + w * (pred_2027[col] - float(base_2026[col])), 2)
            quarterly_rows.append(row)

    forecast_df = pd.DataFrame(quarterly_rows)
    return cleaned_df, forecast_df


def build_interactive_workbook(output_filename: str = "SA_Survival_Index_Model.xlsx") -> None:
    """
    Creates a three-tab Excel workbook (Survival_Dashboard, Historical_2020_2026,
    and Forecast_12M_2027) wired with live Excel formulas, color scales, and an embedded chart.
    """
    print("Now I'm running the program;")
    cleaned_df, forecast_df = prepare_cleaned_and_forecast_tables()
    q4_snapshot = forecast_df[forecast_df["Period"] == "2027-Q4"].sort_values("Province").reset_index(drop=True)

    workbook = openpyxl.Workbook()

    # Tab 1: Interactive Policy Dashboard
    dash_sheet = workbook.active
    dash_sheet.title = "Survival_Dashboard"

    title_font = Font(name="Calibri", size=15, bold=True, color="FFFFFF")
    subtitle_font = Font(name="Calibri", size=10, italic=True, color="E2E8F0")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    param_label_font = Font(name="Calibri", size=10, bold=True, color="0F172A")
    param_input_font = Font(name="Calibri", size=11, bold=True, color="047857")

    navy_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    slate_header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    amber_input_fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
    thin_border = Border(
        left=Side(style="thin", color="CBD5E1"),
        right=Side(style="thin", color="CBD5E1"),
        top=Side(style="thin", color="CBD5E1"),
        bottom=Side(style="thin", color="CBD5E1"),
    )

    dash_sheet.merge_cells("A1:N1")
    dash_sheet["A1"] = "SA SURVIVAL INDEX (2027 FORECAST) — CAN A FAMILY SURVIVE ON R370?"
    dash_sheet["A1"].font = title_font
    dash_sheet["A1"].fill = navy_fill
    dash_sheet["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    dash_sheet.row_dimensions[1].height = 30

    dash_sheet.merge_cells("A2:N2")
    dash_sheet["A2"] = "Manzini's Prediction Lab | Edit yellow parameter cells (B5, E5, H5, K5) to test live grant scenarios."
    dash_sheet["A2"].font = subtitle_font
    dash_sheet["A2"].fill = navy_fill
    dash_sheet["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    dash_sheet.row_dimensions[2].height = 20

    # Interactive control cells in Row 5
    control_cells = [
        ("A5", "Monthly Grant (ZAR):", "B5", 370.0, "R#,##0.00"),
        ("D5", "OECD Scale Step:", "E5", 0.70, "0.00"),
        ("G5", "Grant Weight:", "H5", 0.55, "0%"),
        ("J5", "Resilience Weight:", "K5", 0.45, "0%"),
    ]
    for label_coord, label_text, val_coord, default_val, num_fmt in control_cells:
        dash_sheet[label_coord] = label_text
        dash_sheet[label_coord].font = param_label_font
        dash_sheet[val_coord] = default_val
        dash_sheet[val_coord].font = param_input_font
        dash_sheet[val_coord].fill = amber_input_fill
        dash_sheet[val_coord].number_format = num_fmt
        dash_sheet[val_coord].border = thin_border

    table_headers = [
        "Province", "2027 Unemp %", "2027 Crime", "2027 HIV %",
        "2027 Birth", "2027 SoL", "2027 FPL (R)", "Resilience",
        "1-Person", "2-Person", "3-Person", "4-Person", "5-Person", "6-Person"
    ]
    header_row_idx = 7
    for col_idx, heading_text in enumerate(table_headers, start=1):
        cell = dash_sheet.cell(row=header_row_idx, column=col_idx, value=heading_text)
        cell.font = header_font
        cell.fill = slate_header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = thin_border

    # Write each province with native Excel formulas for Resilience and Family Sizes 1..6
    for offset, row_data in q4_snapshot.iterrows():
        r = header_row_idx + 1 + offset
        dash_sheet.cell(row=r, column=1, value=row_data["Province"]).border = thin_border
        dash_sheet.cell(row=r, column=2, value=row_data["Unemployment_Rate_Pct"]).border = thin_border
        dash_sheet.cell(row=r, column=3, value=row_data["Crime_Rate_Per_100k"]).border = thin_border
        dash_sheet.cell(row=r, column=4, value=row_data["HIV_Prevalence_Pct"]).border = thin_border
        dash_sheet.cell(row=r, column=5, value=row_data["Birth_Rate_Per_1000"]).border = thin_border
        dash_sheet.cell(row=r, column=6, value=row_data["Standard_of_Living_Idx"]).border = thin_border

        fpl_cell = dash_sheet.cell(row=r, column=7, value=row_data["Provincial_FPL_ZAR"])
        fpl_cell.number_format = "R#,##0.00"
        fpl_cell.border = thin_border

        resilience_formula = (
            f"=0.30*MIN(1,MAX(0,(F{r}-40)/40))"
            f"+0.30*MIN(1,MAX(0,(55-B{r})/40))"
            f"+0.20*MIN(1,MAX(0,(75-C{r})/65))"
            f"+0.10*MIN(1,MAX(0,(22-D{r})/18))"
            f"+0.10*MIN(1,MAX(0,(25-E{r})/12))"
        )
        res_cell = dash_sheet.cell(row=r, column=8, value=resilience_formula)
        res_cell.number_format = "0.0%"
        res_cell.border = thin_border

        for fam_size in range(1, 7):
            target_col = 8 + fam_size
            fam_formula = (
                f"=ROUND((($H$5*MIN(1,$B$5/(G{r}*(1+$E$5*({fam_size}-1)))))+($K$5*H{r}))*100,1)"
            )
            idx_cell = dash_sheet.cell(row=r, column=target_col, value=fam_formula)
            idx_cell.number_format = "0.0"
            idx_cell.border = thin_border

    heatmap_rule = ColorScaleRule(
        start_type="num", start_value=18, start_color="FCA5A5",
        mid_type="num", mid_value=38, mid_color="FDE68A",
        end_type="num", end_value=60, end_color="6EE7B7",
    )
    dash_sheet.conditional_formatting.add("I8:N16", heatmap_rule)

    comparison_chart = BarChart()
    comparison_chart.type = "col"
    comparison_chart.style = 10
    comparison_chart.title = "2027 Survival Index: Single Adult vs. 4-Person Family"
    comparison_chart.y_axis.title = "Survival Index (0-100)"
    comparison_chart.x_axis.title = "Province"

    single_adult_ref = Reference(dash_sheet, min_col=9, min_row=7, max_row=16)
    four_person_ref = Reference(dash_sheet, min_col=12, min_row=7, max_row=16)
    province_cats = Reference(dash_sheet, min_col=1, min_row=8, max_row=16)

    comparison_chart.add_data(single_adult_ref, titles_from_data=True)
    comparison_chart.add_data(four_person_ref, titles_from_data=True)
    comparison_chart.set_categories(province_cats)
    comparison_chart.width = 22
    comparison_chart.height = 11
    dash_sheet.add_chart(comparison_chart, "A19")

    # Tab 2: Cleaned Historical Panel (2020-2026)
    hist_sheet = workbook.create_sheet(title="Historical_2020_2026")
    hist_sheet.append(list(cleaned_df.columns))
    for record in cleaned_df.itertuples(index=False):
        hist_sheet.append(list(record))

    # Tab 3: Quarterly 12-Month Forecast (2027 Q1-Q4)
    fc_sheet = workbook.create_sheet(title="Forecast_12M_2027")
    fc_sheet.append(list(forecast_df.columns))
    for record in forecast_df.itertuples(index=False):
        fc_sheet.append(list(record))

    for sheet in workbook.worksheets:
        for column_cells in sheet.columns:
            max_len = max(len(str(c.value or "")) for c in column_cells)
            col_letter = openpyxl.utils.get_column_letter(column_cells[0].column)
            sheet.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 26)

    workbook.save(output_filename)
    print(f"Workbook saved cleanly to {output_filename}.")


if __name__ == "__main__":
    build_interactive_workbook()