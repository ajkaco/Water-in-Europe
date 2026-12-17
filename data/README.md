# Data files and definitions

| File | What it contains | Notes |
|---|---|---|
| `eurostat_table2_household_public_supply_extract.csv` | Extract of Eurostat Water statistics, Table 2 | Missing values are represented by `:`; this is a published-table extract, not the complete unfiltered `env_wat_cat` table. |
| `cleaned_household_water_use.csv` | Clean country-by-year table | Missing values are numeric `NaN` when loaded in pandas. |
| `household_water_use_long.csv` | Same data in long format | One row per country and reference year. |
| `household_water_use_2024_comparison.csv` | Countries with an available 2024 value, sorted highest to lowest | Not a complete EU-27 ranking. |
| `household_water_use_paired_2020_2024.csv` | Countries with values in both 2020 and 2024 | Used for the matched time comparison. |
| `data_coverage_by_year.csv` | Number of countries with data for each reference year | Makes missing-data coverage visible. |

**Main measure:** household water use from public water supply per inhabitant, in m³ per inhabitant.

**Footnote flag:** `footnote_2_neighbouring_year_substitution = True` means Eurostat's Table 2 marks the observation with footnote ², which states that neighbouring reference years are used partly where the exact reference year is unavailable.
