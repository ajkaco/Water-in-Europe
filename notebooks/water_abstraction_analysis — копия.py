"""Person 2 - Freshwater abstraction (Eurostat env_wat_abs)
Run:  python water_abstraction_analysis.py
Needs: pandas, openpyxl, matplotlib
"""
import warnings, openpyxl, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")

FILE = "env_wat_abs_defaultview_spreadsheet.xlsx"
SHEETS = {"Sheet 1": ("total", "gwsw"), "Sheet 2": ("total", "sw"),
          "Sheet 3": ("public", "gwsw"), "Sheet 5": ("agri", "gwsw"),
          "Sheet 7": ("manuf", "gwsw")}          # net-abstraction sheets (9, 10) are not used
NOT_COUNTRIES = ("European Union", "England", "United Kingdom")
SOUTH = ["Spain", "Greece", "Cyprus", "Malta", "Croatia", "Slovenia",
         "Albania", "Montenegro", "North Macedonia", "Serbia"]   # UN 'Southern Europe' + Cyprus (Italy, Portugal: no data)

# ---- 1. read the Eurostat export (year columns alternate value / flag) ----
wb = openpyxl.load_workbook(FILE)
rows = []
for sn, (proc, src) in SHEETS.items():
    ws = wb[sn]
    hdr = next(r for r in range(1, 20) if ws.cell(r, 1).value == "TIME")
    years = {c: int(ws.cell(hdr, c).value) for c in range(2, ws.max_column + 1) if ws.cell(hdr, c).value}
    for r in range(hdr + 2, ws.max_row + 1):
        geo = ws.cell(r, 1).value
        if not geo or geo.startswith(NOT_COUNTRIES): continue
        if ws.cell(r, 1).value in ("Special value", "Observation flags:"): break
        for c, y in years.items():
            v = ws.cell(r, c).value
            if isinstance(v, (int, float)):
                rows.append((geo, y, f"{proc}_{src}", v))
long = pd.DataFrame(rows, columns=["country", "year", "series", "mm3"])
wide = long.pivot_table(index=["country", "year"], columns="series", values="mm3").reset_index()
wide = wide.rename(columns={"total_gwsw": "total", "total_sw": "surface",
                            "public_gwsw": "public_supply", "agri_gwsw": "agriculture",
                            "manuf_gwsw": "manufacturing"})
wide["groundwater"] = wide.total - wide.surface      # total fresh (GW+SW) minus surface water
wide.to_csv("clean_long_format.csv", index=False)

# ---- 2. one comparable row per country: latest year >= 2019 with total AND surface ----
ok = wide[(wide.year >= 2019) & wide.total.notna() & wide.surface.notna()]
ref = ok.sort_values("year").groupby("country").tail(1).set_index("country")
ref["surface_pct"] = ref.surface / ref.total * 100
ref["groundwater_pct"] = ref.groundwater / ref.total * 100
sec = ["public_supply", "agriculture", "manufacturing"]
full = ref[sec].notna().all(axis=1)
ref["other_or_unreported"] = (ref.total - ref[sec].sum(axis=1)).where(full)
for s in sec + ["other_or_unreported"]:
    ref[s + "_pct"] = ref[s] / ref.total * 100
ref["region"] = ["Southern Europe" if c in SOUTH else "Rest of Europe" for c in ref.index]
ref = ref.sort_values("total", ascending=False)
ref.round(1).to_csv("country_summary_latest_year.csv")

# ---- 3. Southern Europe vs rest (agriculture share) ----
a = ref[ref.agriculture.notna()]
grp = a.groupby("region").agg(countries=("total", "size"), total=("total", "sum"),
                              agri=("agriculture", "sum"), median_agri_pct=("agriculture_pct", "median"))
grp["pooled_agri_pct"] = grp.agri / grp.total * 100
grp.round(1).to_csv("southern_vs_rest.csv")
print(grp.round(1)); print(ref[["year", "total", "groundwater_pct", "agriculture_pct"]].round(1))

with pd.ExcelWriter("water_abstraction_results.xlsx") as xw:
    ref.round(1).to_excel(xw, sheet_name="country_summary")
    grp.round(1).to_excel(xw, sheet_name="south_vs_rest")
    wide.to_excel(xw, sheet_name="clean_data", index=False)

# ---- 4. charts ----
C = {"sw": "#2b7bba", "gw": "#8c6d46", "pub": "#2b7bba", "agr": "#5aa469", "man": "#d98c3f", "oth": "#b5b5b5"}
lab = lambda c: f"{c} ({int(ref.year[c])})"

t = ref.total.head(15)[::-1]
fig, ax = plt.subplots(figsize=(9, 6))
ax.barh([lab(c) for c in t.index], t / 1000, color=C["sw"])
ax.set_xlabel("Gross freshwater abstraction (billion m³)"); ax.set_title("Top 15 countries by freshwater abstraction (latest year ≥ 2019)")
plt.tight_layout(); plt.savefig("fig1_top_abstraction.png", dpi=170); plt.close()

r = ref.sort_values("groundwater_pct")
fig, ax = plt.subplots(figsize=(9, 9))
ax.barh([lab(c) for c in r.index], r.surface_pct, color=C["sw"], label="Surface water")
ax.barh([lab(c) for c in r.index], r.groundwater_pct, left=r.surface_pct, color=C["gw"], label="Groundwater")
ax.set_xlabel("Share of total abstraction (%)"); ax.set_title("Source of abstracted freshwater"); ax.legend(loc="lower right")
plt.tight_layout(); plt.savefig("fig2_source_share_stacked.png", dpi=170); plt.close()

s = ref[full].sort_values("agriculture_pct")
fig, ax = plt.subplots(figsize=(9, 8)); left = 0 * s.total
for col, name, colr in [("public_supply", "Public water supply", C["pub"]), ("agriculture", "Agriculture, forestry, fishing", C["agr"]),
                        ("manufacturing", "Manufacturing", C["man"]), ("other_or_unreported", "Other / not reported*", C["oth"])]:
    ax.barh([lab(c) for c in s.index], s[col + "_pct"].clip(lower=0), left=left, color=colr, label=name); left = left + s[col + "_pct"].clip(lower=0)
ax.set_xlabel("Share of total abstraction (%)"); ax.set_title("Abstraction by sector (countries reporting all three sectors)")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.2), ncol=2, fontsize=8)
fig.text(0.01, 0.005, "*Residual = total minus the three sectors shown (e.g. cooling for energy, mining, other).", fontsize=7)
plt.tight_layout(); plt.savefig("fig3_sector_share_stacked.png", dpi=170); plt.close()

b = a.sort_values("agriculture_pct"); colors = [C["agr"] if g == "Southern Europe" else "#c9c9c9" for g in b.region]
fig, ax = plt.subplots(figsize=(9, 8))
ax.barh([lab(c) for c in b.index], b.agriculture_pct, color=colors)
ax.set_xlabel("Agriculture share of total abstraction (%)"); ax.set_title("Agricultural share of abstraction (green = Southern Europe)")
plt.tight_layout(); plt.savefig("fig4_agriculture_south_vs_rest.png", dpi=170); plt.close()
