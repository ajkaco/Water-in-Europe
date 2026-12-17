"""Water Availability in Europe — Person 1 project analysis.

Run from this directory. Reads estat_env_wat_res.tsv and writes tables/charts
to water_analysis_outputs/. Requires pandas, numpy and matplotlib; plotly is
optional and used for the interactive map.
"""

from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

try:
    from IPython.display import display
except ImportError:
    def display(value):
        print(value)



# ----------------------------------------------------------------------------

from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

pd.set_option("display.max_rows", 40)
pd.set_option("display.max_columns", 20)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

DATA_FILE = Path("estat_env_wat_res.tsv")
OUTPUT_DIR = Path("water_analysis_outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

if not DATA_FILE.exists():
    raise FileNotFoundError(
        f"Cannot find {DATA_FILE}. Put the Eurostat TSV file in the same folder as this notebook."
    )



# ----------------------------------------------------------------------------

raw = pd.read_csv(DATA_FILE, sep="\t", dtype=str)

print("Dataset shape:", raw.shape)
print("Original columns:")
print(raw.columns.tolist())

display(raw.head())



# ----------------------------------------------------------------------------

dimension_column = raw.columns[0]
dimensions = raw[dimension_column].str.split(",", n=3, expand=True)
dimensions.columns = ["freq", "wat_proc", "unit", "geo"]

data = pd.concat([dimensions, raw.drop(columns=dimension_column)], axis=1)
data.columns = data.columns.astype(str).str.strip()

year_columns = [column for column in data.columns if re.fullmatch(r"\d{4}", column)]
year_columns = sorted(year_columns, key=int)

print("Cleaned shape:", data.shape)
print("Available years:", year_columns)
print("Water process categories:", sorted(data["wat_proc"].dropna().unique()))
print("Units:", sorted(data["unit"].dropna().unique()))

display(data.head())



# ----------------------------------------------------------------------------

long_data = data.melt(
    id_vars=["freq", "wat_proc", "unit", "geo"],
    value_vars=year_columns,
    var_name="year",
    value_name="raw_value"
)

long_data["year"] = long_data["year"].astype(int)
long_data["value"] = pd.to_numeric(
    long_data["raw_value"].str.extract(r"^\s*(-?\d+(?:\.\d+)?)")[0],
    errors="coerce"
)
long_data["status_flag"] = long_data["raw_value"].str.extract(r"([a-z])\s*$", expand=False)

print("Long-format shape:", long_data.shape)
print("Missing numeric values:", int(long_data["value"].isna().sum()))
print("Status flags found:")
display(long_data["status_flag"].value_counts(dropna=False).rename_axis("status_flag").to_frame("count"))
display(long_data.head())



# ----------------------------------------------------------------------------

EU27 = [
    "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI",
    "FR", "DE", "EL", "HU", "IE", "IT", "LV", "LT", "LU",
    "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"
]

COUNTRY_NAMES = {
    "AT": "Austria", "BE": "Belgium", "BG": "Bulgaria", "HR": "Croatia",
    "CY": "Cyprus", "CZ": "Czechia", "DK": "Denmark", "EE": "Estonia",
    "FI": "Finland", "FR": "France", "DE": "Germany", "EL": "Greece",
    "HU": "Hungary", "IE": "Ireland", "IT": "Italy", "LV": "Latvia",
    "LT": "Lithuania", "LU": "Luxembourg", "MT": "Malta", "NL": "Netherlands",
    "PL": "Poland", "PT": "Portugal", "RO": "Romania", "SK": "Slovakia",
    "SI": "Slovenia", "ES": "Spain", "SE": "Sweden"
}

# Filter to total renewable freshwater resources and per-inhabitant unit.
per_capita_long = long_data.loc[
    (long_data["wat_proc"] == "RFW_RES") &
    (long_data["unit"] == "M3_HAB") &
    (long_data["geo"].isin(EU27))
].copy()

# Pivot so that each country is one row and each year is one column.
per_capita = per_capita_long.pivot(
    index="geo", columns="year", values="value"
).reindex(EU27)
per_capita.index.name = "country_code"
per_capita = per_capita.rename(index=COUNTRY_NAMES)

print("EU-27 countries in analysis:", len(per_capita))
print("Countries with a 2024 value:", int(per_capita[2024].notna().sum()))
print("Countries without a 2024 value:")
print(per_capita.index[per_capita[2024].isna()].tolist())

display(per_capita.tail())



# ----------------------------------------------------------------------------

latest_year = 2024
availability_2024 = per_capita[latest_year].dropna().sort_values(ascending=False)

summary_2024 = availability_2024.describe().to_frame(name="m3_per_inhabitant")
display(summary_2024)

print(f"Countries with data in {latest_year}: {len(availability_2024)} out of {len(EU27)}")
print(f"Mean:   {availability_2024.mean():,.2f} m³ per inhabitant")
print(f"Median: {availability_2024.median():,.2f} m³ per inhabitant")
print(f"Minimum: {availability_2024.min():,.2f} m³ per inhabitant")
print(f"Maximum: {availability_2024.max():,.2f} m³ per inhabitant")



# ----------------------------------------------------------------------------

ranking_2024 = availability_2024.rename_axis("country").reset_index()
ranking_2024.columns = ["country", "m3_per_inhabitant"]
ranking_2024.insert(0, "rank", range(1, len(ranking_2024) + 1))

display(ranking_2024)

print("Highest five countries:")
display(ranking_2024.head(5))
print("Lowest five countries:")
display(ranking_2024.tail(5).sort_values("m3_per_inhabitant"))



# ----------------------------------------------------------------------------

plt.figure(figsize=(10, 8))
plot_data = availability_2024.sort_values(ascending=True)
plt.barh(plot_data.index, plot_data.values)
plt.xlabel("Renewable freshwater resources (m³ per inhabitant)")
plt.ylabel("Country")
plt.title("Renewable freshwater resources per inhabitant in EU countries (2024)")
plt.grid(axis="x", alpha=0.25)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "01_country_ranking_2024.png", dpi=180, bbox_inches="tight")
plt.show()



# ----------------------------------------------------------------------------

REGIONS = {
    "Northern Europe": ["DK", "EE", "FI", "IE", "LV", "LT", "SE"],
    "Southern Europe": ["HR", "CY", "EL", "IT", "MT", "PT", "SI", "ES"],
    "Eastern Europe": ["BG", "CZ", "HU", "PL", "RO", "SK"],
    "Western Europe": ["AT", "BE", "FR", "DE", "LU", "NL"]
}

region_rows = []
for region, codes in REGIONS.items():
    country_values = per_capita[latest_year].reindex([COUNTRY_NAMES[c] for c in codes]).dropna()
    region_rows.append({
        "region": region,
        "countries_in_group": len(codes),
        "countries_with_2024_data": len(country_values),
        "mean_m3_per_inhabitant": country_values.mean(),
        "median_m3_per_inhabitant": country_values.median()
    })

region_summary = pd.DataFrame(region_rows).sort_values("mean_m3_per_inhabitant", ascending=False)
display(region_summary)



# ----------------------------------------------------------------------------

plt.figure(figsize=(9, 5))
region_plot = region_summary.sort_values("mean_m3_per_inhabitant")
plt.barh(region_plot["region"], region_plot["mean_m3_per_inhabitant"])
plt.xlabel("Mean renewable freshwater resources (m³ per inhabitant)")
plt.ylabel("Region")
plt.title("Average freshwater resources per inhabitant by region (2024)")
plt.grid(axis="x", alpha=0.25)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "02_region_comparison_2024.png", dpi=180, bbox_inches="tight")
plt.show()



# ----------------------------------------------------------------------------

# Descriptive trend using all available EU observations in each year.
year_summary = pd.DataFrame({
    "mean": per_capita.mean(axis=0),
    "median": per_capita.median(axis=0),
    "countries_with_data": per_capita.count(axis=0)
}).sort_index()

display(year_summary.tail(15))

# Balanced 2020-2024 cohort: countries with data in all five years.
recent_years = [2020, 2021, 2022, 2023, 2024]
recent_cohort = per_capita[recent_years].dropna()
recent_trend = pd.DataFrame({
    "mean": recent_cohort.mean(axis=0),
    "median": recent_cohort.median(axis=0)
})

print("Countries included in the balanced 2020-2024 comparison:", len(recent_cohort))
print(", ".join(recent_cohort.index.tolist()))
display(recent_trend)



# ----------------------------------------------------------------------------

plt.figure(figsize=(9, 5))
plt.plot(recent_trend.index, recent_trend["mean"], marker="o", label="Mean")
plt.plot(recent_trend.index, recent_trend["median"], marker="s", label="Median")
plt.xlabel("Year")
plt.ylabel("Renewable freshwater resources (m³ per inhabitant)")
plt.title(f"Freshwater availability per inhabitant, same {len(recent_cohort)} EU countries (2020–2024)")
plt.xticks(recent_years)
plt.grid(alpha=0.25)
plt.legend()
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "03_recent_trend_2020_2024.png", dpi=180, bbox_inches="tight")
plt.show()



# ----------------------------------------------------------------------------

selected_countries = ["Croatia", "Finland", "Sweden", "Malta", "Poland", "Spain"]

plt.figure(figsize=(11, 6))
for country in selected_countries:
    if country in per_capita.index:
        series = per_capita.loc[country].dropna()
        plt.plot(series.index, series.values, marker="o", markersize=3, label=country)

plt.xlabel("Year")
plt.ylabel("Renewable freshwater resources (m³ per inhabitant)")
plt.title("Renewable freshwater resources over time — selected countries")
plt.grid(alpha=0.25)
plt.legend(ncol=2)
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "04_selected_country_trends.png", dpi=180, bbox_inches="tight")
plt.show()



# ----------------------------------------------------------------------------

total_volume_long = long_data.loc[
    (long_data["wat_proc"] == "RFW_RES") &
    (long_data["unit"] == "MIO_M3") &
    (long_data["geo"].isin(EU27)) &
    (long_data["year"] == latest_year)
].copy()

total_volume_2024 = (
    total_volume_long.set_index("geo")["value"]
    .reindex(EU27)
    .dropna()
    .sort_values(ascending=False)
)
total_ranking = total_volume_2024.rename_axis("country_code").reset_index(name="million_m3")
total_ranking.insert(1, "country", total_ranking["country_code"].map(COUNTRY_NAMES))
total_ranking.insert(0, "rank", range(1, len(total_ranking) + 1))

display(total_ranking.head(10))



# ----------------------------------------------------------------------------

try:
    import plotly.express as px

    ISO3 = {
        "AT": "AUT", "BE": "BEL", "BG": "BGR", "HR": "HRV", "CY": "CYP",
        "CZ": "CZE", "DK": "DNK", "EE": "EST", "FI": "FIN", "FR": "FRA",
        "DE": "DEU", "EL": "GRC", "HU": "HUN", "IE": "IRL", "IT": "ITA",
        "LV": "LVA", "LT": "LTU", "LU": "LUX", "MT": "MLT", "NL": "NLD",
        "PL": "POL", "PT": "PRT", "RO": "ROU", "SK": "SVK", "SI": "SVN",
        "ES": "ESP", "SE": "SWE"
    }

    map_data = ranking_2024.copy()
    code_by_country = {name: code for code, name in COUNTRY_NAMES.items()}
    map_data["country_code"] = map_data["country"].map(code_by_country)
    map_data["iso3"] = map_data["country_code"].map(ISO3)

    fig = px.choropleth(
        map_data,
        locations="iso3",
        color="m3_per_inhabitant",
        hover_name="country",
        color_continuous_scale="Blues",
        locationmode="ISO-3",
        scope="europe",
        labels={"m3_per_inhabitant": "m³ per inhabitant"},
        title="Renewable freshwater resources per inhabitant in EU countries (2024)"
    )
    fig.write_html(OUTPUT_DIR / "05_europe_map_2024.html", include_plotlyjs="cdn")
    fig.show()
except ImportError:
    print("Plotly is not installed. Install it with: pip install plotly")
except Exception as error:
    print("The interactive map could not be displayed in this environment:", error)



# ----------------------------------------------------------------------------

# Cleaned, country-level per-capita data (EU-27, all available years).
cleaned_export = per_capita.copy()
cleaned_export.insert(0, "country", cleaned_export.index)
cleaned_export.to_csv(OUTPUT_DIR / "cleaned_eu27_freshwater_per_capita.csv", index=False)

ranking_2024.to_csv(OUTPUT_DIR / "eu27_freshwater_ranking_2024.csv", index=False)
region_summary.to_csv(OUTPUT_DIR / "eu27_region_summary_2024.csv", index=False)
year_summary.to_csv(OUTPUT_DIR / "eu27_year_summary.csv")
total_ranking.to_csv(OUTPUT_DIR / "eu27_total_resources_ranking_2024.csv", index=False)

print("Exported files:")
for path in sorted(OUTPUT_DIR.iterdir()):
    print("-", path.name)
