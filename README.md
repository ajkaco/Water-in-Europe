# Person 3 – Water consumption in Europe

This is my part of the group project about water availability, consumption, scarcity and wastewater management in Europe. The aim is to compare household water use from public water supply between EU countries and look at the change over time.

## What is included

- `data/` – the Eurostat published-table extract, cleaned CSV files, comparison tables and a short data dictionary.
- `notebooks/Person3_Water_Consumption.ipynb` – the Jupyter Notebook with the data checks, statistics and four charts.
- `visualisations/` – PNG versions of the charts created in the notebook.
- `report/person3_report_section.md` – a written section that can be used in the group's final report.
- `scripts/download_full_env_wat_cat.py` – optional script to download the full current Eurostat `env_wat_cat` dataset for a wider sector analysis.

## Important note about the dataset

The main analysis uses Eurostat's published **Table 2: Household water use from public water supply, 1990–2024**. Eurostat lists `env_wat_cat` and `demo_gind` as its sources. This is a household/public-supply indicator, not a full comparison of all economic sectors and not a complete unfiltered download of `env_wat_cat`. The missing values are kept missing. The optional downloader retrieves the complete table so the economic-sector dimensions can be examined separately.

## How to open and run the notebook in Jupyter

1. Download this project folder or clone the GitHub repository.
2. Install Python (Anaconda is also fine) if it is not already installed.
3. Open a terminal or Anaconda Prompt in the main `person3_github_ready` folder.
4. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Start Jupyter Notebook:

   ```bash
   jupyter notebook
   ```

   Or, if you use JupyterLab:

   ```bash
   jupyter lab
   ```

6. Open `notebooks/Person3_Water_Consumption.ipynb`.
7. Select **Kernel → Restart & Run All** (or **Run → Run All Cells**).
8. The notebook reads the CSV from the `data` folder and saves the charts to `visualisations`.

The main notebook does not need internet access because the data extract is already included.

## Optional: download the full assigned dataset

If I want to analyse water use by economic activity and supply category, I can run this from the main project folder (internet connection required):

```bash
python scripts/download_full_env_wat_cat.py
```

It downloads the current Eurostat `env_wat_cat` dataset and saves it as `data/env_wat_cat_full_download.csv`. The exact categories should be checked in the printed output before making sector comparisons. I should not add total categories to their subcategories because they can overlap.

## Data source

- Eurostat (2026), [Water statistics](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Water_statistics), Table 2.
- Eurostat dataset [`env_wat_cat`](https://ec.europa.eu/eurostat/databrowser/view/env_wat_cat/default/table?lang=en).
- Eurostat dataset [`demo_gind`](https://ec.europa.eu/eurostat/databrowser/view/demo_gind/default/table?lang=en).
- Eurostat [water statistics metadata](https://ec.europa.eu/eurostat/cache/metadata/EN/env_nwat_esms.htm).

## Before submitting

- Add my name and the group name to the notebook.
- Run all cells and check that all four charts appear.
- Check the final outputs and make sure I can explain the results.
- Keep the data source and limitations in the report.
