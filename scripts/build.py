"""Build the World Factbook tables from the factbook.json snapshot in archive/.

Usage: python3 scripts/build.py <factbook.json directory> <country-codes.csv>

Writes:
  data/countries.csv  one row per country or entity: key figures as numbers, each with its reference year
  data/fields.csv     every field of every entity as text (HTML removed): the whole Factbook in one table
"""
import csv
import glob
import html
import json
import os
import re
import sys

SRC, CODES = sys.argv[1], sys.argv[2]
MULT = {"thousand": 1e3, "million": 1e6, "billion": 1e9, "trillion": 1e12}
NUM = re.compile(r"(-?\$?-?[\d,]*\.?\d+)\s*(thousand|million|billion|trillion)?")
YEAR = re.compile(r"\((?:FY\s*)?(?:[A-Z][a-z]+\.? )?(\d{4})(?:/\d{2,4})?(?:-\d{2,4})?\s*(?:est\.?)?\)")


def clean(s):
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def parse(text):
    """First number in a Factbook text value, scaled, and the year in brackets after it."""
    if not text:
        return None, None
    t = clean(text)
    lead = YEAR.match(t)  # a few entries put the year first: "(2017 est.) 77.9"
    if lead:
        t = t[lead.end():].strip() + f" ({lead.group(1)} est.)"
    if t.upper().startswith("NA"):
        return None, None
    m = NUM.match(t)  # only values that start with the number; prose such as "estimated 20-30%" is left out
    if not m:
        return None, None
    v = float(m.group(1).replace("$", "").replace(",", ""))
    if m.group(2):
        v *= MULT[m.group(2)]
    y = YEAR.search(t[m.end():])
    return v, int(y.group(1)) if y else None


def get(d, cat, field, sub=None):
    """Text of a field; for year-keyed fields ('Exports 2024', 'Exports 2023'...) the latest year."""
    f = d.get(cat, {}).get(field)
    if f is None:
        return None
    if sub is None:
        if "text" in f:
            return f["text"]
        dated = sorted((k for k in f if re.search(r"\b(19|20)\d{2}$", k.strip())), key=lambda k: k.strip()[-4:])
        if dated:
            return f[dated[-1]]["text"]
        return None
    for k, v in f.items():
        if k.strip() == sub and isinstance(v, dict):
            return v.get("text")
    return f.get("text")  # a few entities give the field as a single value without the named part


# column -> (category, field, subfield or None, unit note)
NUMERIC = {
    "area_km2": ("Geography", "Area", "total", "sq km"),
    "population": ("People and Society", "Population", "total", "people"),
    "median_age": ("People and Society", "Median age", "total", "years"),
    "population_growth_pct": ("People and Society", "Population growth rate", None, "% a year"),
    "birth_rate": ("People and Society", "Birth rate", None, "births per 1,000 people"),
    "death_rate": ("People and Society", "Death rate", None, "deaths per 1,000 people"),
    "net_migration_rate": ("People and Society", "Net migration rate", None, "migrants per 1,000 people"),
    "urban_pct": ("People and Society", "Urbanization", "urban population", "% of population"),
    "life_expectancy": ("People and Society", "Life expectancy at birth", "total population", "years"),
    "infant_mortality": ("People and Society", "Infant mortality rate", "total", "deaths per 1,000 live births"),
    "fertility_rate": ("People and Society", "Total fertility rate", None, "children per woman"),
    "obesity_pct": ("People and Society", "Obesity - adult prevalence rate", None, "% of adults"),
    "gdp_ppp_usd": ("Economy", "Real GDP (purchasing power parity)", None, "US dollars, PPP"),
    "gdp_per_capita_ppp_usd": ("Economy", "Real GDP per capita", None, "US dollars, PPP"),
    "gdp_official_usd": ("Economy", "GDP (official exchange rate)", None, "US dollars"),
    "gdp_growth_pct": ("Economy", "Real GDP growth rate", None, "%"),
    "inflation_pct": ("Economy", "Inflation rate (consumer prices)", None, "%"),
    "unemployment_pct": ("Economy", "Unemployment rate", None, "% of labour force"),
    "public_debt_pct_gdp": ("Economy", "Public debt", None, "% of GDP"),
    "exports_usd": ("Economy", "Exports", None, "US dollars"),
    "imports_usd": ("Economy", "Imports", None, "US dollars"),
    "military_spending_pct_gdp": ("Military and Security", "Military expenditures", None, "% of GDP"),
    "electricity_access_pct": ("Energy", "Electricity access", "electrification - total population", "% of population"),
    "co2_emissions_tonnes": ("Environment", "Carbon dioxide emissions", "total emissions", "tonnes of CO2"),
    "internet_users_pct": ("Communications", "Internet users", "percent of population", "% of population"),
}
NO_YEAR = {"area_km2"}
# entities without a conventional short form
SPECIAL = {"XX": "World", "EE": "European Union", "OO": "Southern Ocean", "XO": "Indian Ocean",
           "XQ": "Arctic Ocean", "ZH": "Atlantic Ocean", "ZN": "Pacific Ocean"}

codes = {}
with open(CODES, newline="") as f:
    for r in csv.DictReader(f):
        if r["FIPS"]:
            for fips in r["FIPS"].split(","):
                codes[fips.strip().upper()] = r["ISO3166-1-Alpha-3"]
# country-codes lists Kosovo's FIPS code (KV) under Serbia; Kosovo has no ISO 3166-1 code
codes.pop("KV", None)
# Entities with an ISO code that are not countries in the Factbook's sense, and Kosovo, which has no ISO code
NOT_COUNTRY = {"AY", "GZ", "WE"}  # Antarctica, Gaza Strip, West Bank
COUNTRY_WITHOUT_ISO = {"KV"}  # Kosovo

countries, fields = [], []
for path in sorted(glob.glob(os.path.join(SRC, "*", "*.json"))):
    region = os.path.basename(os.path.dirname(path))
    if region == "meta":
        continue
    gec = os.path.basename(path)[:-5].upper()
    d = json.load(open(path))
    name = clean(get(d, "Government", "Country name", "conventional short form") or "")
    if not name or name.lower() == "none":
        name = clean(get(d, "Government", "Country name", "local short form") or "")
    if not name or name.lower() == "none":
        name = clean(get(d, "Government", "Country name", "conventional long form") or "") or gec
    name = SPECIAL.get(gec, name)
    kind = "world" if gec == "XX" else "ocean" if region == "oceans" else "union" if gec == "EE" else (
        "country" if gec in COUNTRY_WITHOUT_ISO else
        "dependency or special area" if get(d, "Government", "Dependency status") or not codes.get(gec) or gec in NOT_COUNTRY
        else "country")
    row = {"gec": gec, "iso3": codes.get(gec, ""), "name": name, "type": kind, "region": region,
           "capital": clean(get(d, "Government", "Capital", "name") or "")}
    for col, (cat, fld, sub, _) in NUMERIC.items():
        v, y = parse(get(d, cat, fld, sub))
        if col == "area_km2" and v == 0:  # Holy See: total given as "0 sq km", land as "0.44 sq km"
            v, y = parse(get(d, cat, fld, "land"))
        row[col] = "" if v is None else (f"{v:.0f}" if abs(v) >= 1000 else f"{v:g}")
        if col not in NO_YEAR:
            row[col + "_year"] = y if (v is not None and y) else ""
    countries.append(row)

    for cat, block in d.items():
        if not isinstance(block, dict):
            continue
        for fld, val in block.items():
            # a field is either {"text": ...} (plus perhaps a "note") or a set of named parts, each {"text": ...}
            items = [("" if k == "text" else k, v) for k, v in val.items()]
            for sub, v in items:
                text = v.get("text") if isinstance(v, dict) else v if isinstance(v, str) else None
                if text:
                    fields.append({"gec": gec, "name": name, "category": cat, "field": fld.strip(),
                                   "subfield": sub.strip() or "value", "text": clean(text)})

# Checks: the build stops if any fails.
assert len(countries) > 250, len(countries)
assert len({r["gec"] for r in countries}) == len(countries)
world = next(r for r in countries if r["gec"] == "XX")
assert 7.5e9 < float(world["population"]) < 8.5e9, world["population"]
uk = next(r for r in countries if r["gec"] == "UK")
assert uk["iso3"] == "GBR" and 60e6 < float(uk["population"]) < 75e6
for r in countries:
    for col in ("median_age", "life_expectancy", "fertility_rate"):
        if r[col]:
            assert 0 < float(r[col]) < 100, (r["name"], col, r[col])
    for col in ("urban_pct", "internet_users_pct", "electricity_access_pct", "obesity_pct"):
        if r[col]:
            assert 0 <= float(r[col]) <= 100, (r["name"], col, r[col])

os.makedirs("data", exist_ok=True)
for name, rows in (("countries", countries), ("fields", fields)):
    with open(f"data/{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(name, len(rows))
