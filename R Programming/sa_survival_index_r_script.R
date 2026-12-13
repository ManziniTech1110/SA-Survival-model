# 3 December 2026
# SA Survival Index - Can A Family Survive On R370?
# Author: Lethabo Manzini (Manzini's Prediction Lab)
#
# Built this R verification script right after finishing the Python model to make sure
# base R linear models (lm) and approx() linear interpolation produced the exact same
# provincial rankings. Using explicit intermediate variables here makes the tidyverse
# pipeline easy to read during a code review.
#
# Disclaimer: Education and data analysis only. For HIV health advice, visit a clinic or doctor.

library(dplyr)
library(tidyr)
library(purrr)

cat("Now I'm running the program;\n")

# Step 1: Load the raw 2020-2026 provincial file (or build it if missing) and interpolate gaps
raw_csv_path <- "sa_provincial_raw_2020_2026.csv"

if (!file.exists(raw_csv_path)) {
  cat("Raw CSV not found in folder — creating sa_provincial_raw_2020_2026.csv first...\n")
  raw_provincial_df <- tibble::tribble(
    ~Province, ~Year, ~Unemployment_Rate_Pct, ~Crime_Rate_Per_100k, ~HIV_Prevalence_Pct, ~Birth_Rate_Per_1000, ~Standard_of_Living_Idx, ~Provincial_FPL_ZAR,
    "Eastern Cape", 2020, 43.8, 55.2, 13.8, 21.4, 48.2, 591,
    "Eastern Cape", 2021, 47.1, 62.1, 13.7, 21.0, 47.5, 630,
    "Eastern Cape", 2022, 42.4, 66.8, 13.5, 20.6, 48.0, 670,
    "Eastern Cape", 2023, 41.9, 68.2, 13.4, 20.2, 48.6, 768,
    "Eastern Cape", 2024, 41.0, 64.5, 13.2, 19.9, 49.1, 804,
    "Eastern Cape", 2025, 42.8, 60.1, 13.1, 19.6, 49.5, 864,
    "Eastern Cape", 2026, 44.3, 56.4, 12.9, 19.3, 50.0, 904,
    "Free State", 2020, 35.5, 31.4, 15.4, 18.8, 56.5, 567,
    "Free State", 2021, 38.1, 34.8, 15.2, 18.5, 55.8, 605,
    "Free State", 2022, 36.5, 35.9, 15.0, 18.2, 56.1, 643,
    "Free State", 2023, 37.0, 34.2, 14.8, 17.9, 56.4, 737,
    "Free State", 2024, 38.2, 33.0, 14.6, 17.6, 56.8, 772,
    "Free State", 2025, 38.7, 31.5, 14.4, 17.4, 57.1, 829,
    "Free State", 2026, 39.1, 30.2, 14.2, 17.1, 57.4, 868,
    "Gauteng", 2020, 33.7, 28.5, 12.4, 17.9, 71.8, 603,
    "Gauteng", 2021, 36.6, 33.2, 12.3, 17.6, 70.9, 643,
    "Gauteng", 2022, 33.7, 36.8, 12.1, 17.3, 71.2, 683,
    "Gauteng", 2023, 34.4, 38.1, 12.0, 17.0, 71.5, 783,
    "Gauteng", 2024, 34.8, 36.4, 11.8, 16.8, 71.9, 820,
    "Gauteng", 2025, 35.2, 34.1, 11.7, 16.5, 72.3, 881,
    "Gauteng", 2026, 35.7, 32.5, 11.5, 16.3, 72.8, 922,
    "KwaZulu-Natal", 2020, 29.6, 41.8, 18.2, 21.1, 54.0, 579,
    "KwaZulu-Natal", 2021, 33.2, 52.4, 18.0, 20.7, 53.1, 618,
    "KwaZulu-Natal", 2022, 31.4, 55.1, 17.7, 20.3, 53.5, 656,
    "KwaZulu-Natal", 2023, 31.0, 52.8, 17.5, 19.9, 54.1, 752,
    "KwaZulu-Natal", 2024, 31.8, 48.9, 17.2, 19.6, 54.6, 788,
    "KwaZulu-Natal", 2025, 32.6, 44.2, 17.0, 19.3, 55.0, 846,
    "KwaZulu-Natal", 2026, 33.3, 41.0, 16.8, 19.0, 55.5, 886,
    "Limpopo", 2020, 26.3, 14.2, 9.4, 22.8, 47.5, 562,
    "Limpopo", 2021, 32.5, 16.5, 9.3, 22.4, 47.0, 599,
    "Limpopo", 2022, 31.8, 17.8, 9.2, 22.0, 47.6, 636,
    "Limpopo", 2023, 30.8, 17.1, 9.1, 21.6, NA, 730,
    "Limpopo", 2024, 31.4, 16.2, 9.0, 21.2, 48.9, 764,
    "Limpopo", 2025, 30.6, 15.3, 8.9, 20.9, 49.4, 821,
    "Limpopo", 2026, 30.2, 14.8, 8.8, 20.6, 50.1, 859,
    "Mpumalanga", 2020, 27.8, 22.6, 16.3, 20.9, 53.2, 573,
    "Mpumalanga", 2021, 37.5, 26.8, 16.1, 20.5, 52.6, 612,
    "Mpumalanga", 2022, 36.1, 28.4, 15.9, 20.1, 53.0, 650,
    "Mpumalanga", 2023, 35.2, 27.9, 15.7, 19.7, 53.5, 745,
    "Mpumalanga", 2024, 36.5, 26.5, 15.5, 19.4, 54.0, 780,
    "Mpumalanga", 2025, 37.1, 25.1, 15.3, 19.1, 54.4, 838,
    "Mpumalanga", 2026, 37.8, 24.0, 15.1, 18.8, 54.9, 877,
    "Northern Cape", 2020, 26.0, 26.4, 7.5, 19.5, 57.8, 608,
    "Northern Cape", 2021, NA, 28.9, 7.4, 19.2, 57.1, 649,
    "Northern Cape", 2022, 25.9, 30.2, 7.3, 18.9, 57.4, 690,
    "Northern Cape", 2023, 28.1, 29.5, 7.2, 18.6, 57.8, 790,
    "Northern Cape", 2024, 29.5, 28.8, 7.1, 18.3, 58.1, 828,
    "Northern Cape", 2025, 29.8, 27.9, 7.0, 18.0, 58.5, 889,
    "Northern Cape", 2026, 30.0, 27.2, 6.9, 17.8, 58.9, 931,
    "North West", 2020, 30.2, 23.1, 13.2, 19.8, 52.1, 573,
    "North West", 2021, 35.7, 26.4, 13.0, 19.5, 51.4, 612,
    "North West", 2022, 36.8, 28.1, 12.9, 19.1, 51.7, 650,
    "North West", 2023, 38.5, 29.4, 12.7, 18.8, 52.0, 745,
    "North West", 2024, 39.0, 30.8, 12.6, 18.5, 52.3, 780,
    "North West", 2025, 38.4, 32.1, 12.4, 18.2, 52.6, 838,
    "North West", 2026, 38.1, 33.5, 12.3, 18.0, 52.9, 877,
    "Western Cape", 2020, 21.6, 54.6, 6.8, 16.8, 73.5, 597,
    "Western Cape", 2021, 26.3, 57.8, 6.7, 16.5, 72.8, 636,
    "Western Cape", 2022, 25.2, 58.2, 6.6, 16.2, 73.2, 676,
    "Western Cape", 2023, 20.9, 61.5, 6.5, 16.0, 73.8, 775,
    "Western Cape", 2024, 20.3, 60.2, 6.4, 15.7, 74.4, 812,
    "Western Cape", 2025, 19.8, 57.9, 6.3, 15.5, 75.0, 872,
    "Western Cape", 2026, 19.4, 55.8, 6.2, 15.3, 75.6, 913
  )
  write.csv(raw_provincial_df, raw_csv_path, row.names = FALSE)
} else {
  raw_provincial_df <- read.csv(raw_csv_path)
}

indicators_to_clean <- c(
  "Unemployment_Rate_Pct",
  "Crime_Rate_Per_100k",
  "HIV_Prevalence_Pct",
  "Birth_Rate_Per_1000",
  "Standard_of_Living_Idx",
  "Provincial_FPL_ZAR"
)

cleaned_provincial_df <- raw_provincial_df %>%
  arrange(Province, Year) %>%
  group_by(Province) %>%
  mutate(across(
    all_of(indicators_to_clean),
    ~ round(approx(Year, ., xout = Year, rule = 2)$y, 2)
  )) %>%
  ungroup()

write.csv(cleaned_provincial_df, "sa_provincial_cleaned_2020_2026.csv", row.names = FALSE)
cat("Step 1 complete: Missing provincial values interpolated.\n")

# Step 2: Project the next 12 months (2027-Q1 to 2027-Q4) per province using damped trends
forecast_single_province <- function(province_slice) {
  stabilized_years <- province_slice %>% filter(Year >= 2023)
  damping_factor <- 0.85
  srd_grant_amount <- 370.0

  predicted_2027_values <- map_dbl(indicators_to_clean, function(col_name) {
    trend_formula <- as.formula(paste(col_name, "~ Year"))
    linear_fit <- lm(trend_formula, data = stabilized_years)
    raw_2027_est <- predict(linear_fit, newdata = data.frame(Year = 2027))
    latest_2026_val <- tail(stabilized_years[[col_name]], 1)
    damped_val <- latest_2026_val + damping_factor * (raw_2027_est - latest_2026_val)
    round(damped_val, 2)
  })
  names(predicted_2027_values) <- indicators_to_clean

  anchor_2026 <- province_slice %>% filter(Year == 2026)

  map_dfr(1:4, function(quarter_idx) {
    step_fraction <- quarter_idx / 4.0
    period_name <- paste0("2027-Q", quarter_idx)
    months_ahead <- quarter_idx * 3

    tibble(
      Province = anchor_2026$Province,
      Period = period_name,
      Months_Ahead = months_ahead,
      Unemployment_Rate_Pct = round(anchor_2026$Unemployment_Rate_Pct + step_fraction * (predicted_2027_values["Unemployment_Rate_Pct"] - anchor_2026$Unemployment_Rate_Pct), 2),
      Crime_Rate_Per_100k = round(anchor_2026$Crime_Rate_Per_100k + step_fraction * (predicted_2027_values["Crime_Rate_Per_100k"] - anchor_2026$Crime_Rate_Per_100k), 2),
      HIV_Prevalence_Pct = round(anchor_2026$HIV_Prevalence_Pct + step_fraction * (predicted_2027_values["HIV_Prevalence_Pct"] - anchor_2026$HIV_Prevalence_Pct), 2),
      Birth_Rate_Per_1000 = round(anchor_2026$Birth_Rate_Per_1000 + step_fraction * (predicted_2027_values["Birth_Rate_Per_1000"] - anchor_2026$Birth_Rate_Per_1000), 2),
      Standard_of_Living_Idx = round(anchor_2026$Standard_of_Living_Idx + step_fraction * (predicted_2027_values["Standard_of_Living_Idx"] - anchor_2026$Standard_of_Living_Idx), 2),
      Provincial_FPL_ZAR = round(anchor_2026$Provincial_FPL_ZAR + step_fraction * (predicted_2027_values["Provincial_FPL_ZAR"] - anchor_2026$Provincial_FPL_ZAR), 2),
      SRD_Grant_ZAR = srd_grant_amount
    )
  })
}

forecast_2027_df <- cleaned_provincial_df %>%
  group_split(Province) %>%
  map_dfr(forecast_single_province)

write.csv(forecast_2027_df, "sa_provincial_12m_forecast_2027.csv", row.names = FALSE)
cat("Step 2 complete: 12-month provincial projections ready.\n")

# Step 3: Compute the 0-100 Survival Index across family sizes 1 to 6
clamp_unit_interval <- function(x) {
  pmin(1, pmax(0, x))
}

grant_component_weight <- 0.55
resilience_component_weight <- 0.45

q4_2027_snapshot <- forecast_2027_df %>%
  filter(Period == "2027-Q4") %>%
  mutate(
    sol_component = clamp_unit_interval((Standard_of_Living_Idx - 40) / 40),
    unemp_component = clamp_unit_interval((55 - Unemployment_Rate_Pct) / 40),
    crime_component = clamp_unit_interval((75 - Crime_Rate_Per_100k) / 65),
    hiv_component = clamp_unit_interval((22 - HIV_Prevalence_Pct) / 18),
    birth_component = clamp_unit_interval((25 - Birth_Rate_Per_1000) / 12),
    structural_resilience = (0.30 * sol_component) +
                            (0.30 * unemp_component) +
                            (0.20 * crime_component) +
                            (0.10 * hiv_component) +
                            (0.10 * birth_component)
  )

survival_index_matrix <- q4_2027_snapshot %>%
  crossing(Family_Size = 1:6) %>%
  mutate(
    Equivalent_Adults = 1 + 0.7 * (Family_Size - 1),
    Required_Food_ZAR = round(Provincial_FPL_ZAR * Equivalent_Adults, 2),
    Grant_Coverage = pmin(1, SRD_Grant_ZAR / Required_Food_ZAR),
    Survival_Index = round((grant_component_weight * Grant_Coverage + resilience_component_weight * structural_resilience) * 100, 1)
  ) %>%
  select(Province, Family_Size, Survival_Index) %>%
  pivot_wider(names_from = Family_Size, values_from = Survival_Index, names_prefix = "Family_") %>%
  arrange(desc(Family_4))

write.csv(survival_index_matrix, "sa_survival_index_matrix_2027.csv", row.names = FALSE)
cat("Step 3 complete: Final 2027 Survival Index matrix:\n")
print(survival_index_matrix)