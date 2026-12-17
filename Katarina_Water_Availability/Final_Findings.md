# Water Availability in Europe — Person 1

## Research objective

This analysis investigates how renewable freshwater availability differs between EU-27 countries, how the differences vary across broad European regions, and how availability changed over time.

## Data and method

**Source:** Eurostat, `env_wat_res` — Renewable freshwater resources.  
**Indicator:** `RFW_RES` (total renewable freshwater resources).  
**Main comparison unit:** `M3_HAB` (cubic metres per inhabitant).  
**Time span in the supplied extract:** 1970–2024.

The TSV file was loaded with pandas. The combined dimension column was split into frequency, water-process, unit and country code. The annual columns were reshaped from wide to long format with `melt()`. Numeric values were extracted from Eurostat cells, while missing markers were converted to `NaN` and status flags were retained in a separate field. The analysis then selected EU-27 countries and `RFW_RES`. Per-inhabitant resources were used for cross-country comparisons; total volume (`MIO_M3`) was analysed separately.

## Country comparison in 2024

There are reported 2024 values for 20 of the 27 EU countries. The five highest values are:

| Rank | Country | m³ per inhabitant |
|---:|---|---:|
| 1 | Croatia | 26,297.06 |
| 2 | Finland | 22,147.50 |
| 3 | Sweden | 19,613.50 |
| 4 | Estonia | 18,176.42 |
| 5 | Latvia | 17,906.15 |

The five lowest values are Malta (62.56), Cyprus (272.91), Romania (1,217.09), Poland (1,678.60) and Czechia (1,683.17) m³ per inhabitant. Across all 20 countries with data, the unweighted mean is 9,856.70 and the median is 8,046.00 m³ per inhabitant.

Austria, Denmark, Greece, Italy, Lithuania, Luxembourg and Portugal do not have a 2024 value in the supplied extract. They are treated as missing rather than zero.

## Regional comparison

The regional groups are a simplified geographical classification. Averages are unweighted means of the countries with available observations.

| Region | Countries with 2024 data | Mean | Median |
|---|---:|---:|---:|
| Northern Europe | 5 of 7 | 17,490.46 | 18,176.42 |
| Southern Europe | 5 of 8 | 9,126.73 | 2,541.57 |
| Eastern Europe | 6 of 6 | 7,987.51 | 7,157.95 |
| Western Europe | 4 of 6 | 4,030.78 | 3,627.34 |

Values are in m³ per inhabitant. Northern Europe has the highest regional mean and median among the observed countries. The Southern European mean is strongly influenced by Croatia's high value, which is why its median is much lower. The regional results are limited by missing country observations.

## Changes over time

For the recent trend, the same 20 countries with observations in every year from 2020 to 2024 were used. Their mean renewable freshwater resources per inhabitant were 9,398.02 in 2020, 8,882.51 in 2021, 7,805.03 in 2022, 10,776.28 in 2023 and 9,856.70 in 2024. The values fluctuate rather than showing a steady increase or decrease. The 2024 mean is approximately 4.9% above the 2020 mean.

## Total volume and per-inhabitant comparison

France has the highest reported total renewable freshwater volume in 2024 (274,519.67 million m³), while Croatia ranks first per inhabitant. Total volume is influenced by country size and population. The per-inhabitant indicator is therefore more suitable for comparing the relative availability of renewable freshwater between countries.

## Conclusion

Renewable freshwater availability differs substantially across the EU. Croatia, Finland, Sweden, Estonia and Latvia have the highest reported values per inhabitant in 2024, while Malta and Cyprus have the lowest. Northern Europe has the highest regional mean and median in the available data, although important differences exist within each region. The recent time series fluctuates, with a low in 2022 and a peak in 2023.

These findings describe natural renewable freshwater availability; they do not measure water consumption, water scarcity caused by demand, water quality or wastewater treatment. Therefore, a country with more renewable freshwater cannot automatically be considered to manage water better. The team's other datasets are needed to answer that central question.

## Figures and supporting files

The `water_analysis_outputs/` folder contains the country ranking, regional comparison, recent trend, selected-country time series, interactive European map, cleaned dataset and exported summary tables. The Jupyter notebook contains the full reproducible analysis.

**Source:** [Eurostat — Renewable freshwater resources (`env_wat_res`)](https://ec.europa.eu/eurostat/databrowser/view/env_wat_res/default/table?lang=en)
