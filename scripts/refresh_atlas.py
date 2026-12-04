"""Build the World Explorer offline data snapshot using Python 3.10+ (stdlib only)."""

import argparse
import csv
import io
import json
import math
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YEARS = list(range(2000, 2024))
COUNTRY_URL = "https://api.worldbank.org/v2/zh/country?format=json&per_page=400"
MAP_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.2/"
           "geojson/ne_110m_admin_0_countries.geojson")
INDICATORS = {
    "gdp": ("国内生产总值", "美元", "NY.GDP.MKTP.CD"),
    "population": ("总人口", "人", "SP.POP.TOTL"),
    "gdpPerCapita": ("人均 GDP", "美元/人", "NY.GDP.PCAP.CD"),
    "urban": ("城镇人口占比", "%", "SP.URB.TOTL.IN.ZS"),
    "life": ("出生时预期寿命", "年", "SP.DYN.LE00.IN"),
    "industry": ("工业增加值占 GDP", "%", "NV.IND.TOTL.ZS"),
    "research": ("研发支出占 GDP", "%", "GB.XPD.RSDV.GD.ZS"),
}


def fetch_files(cache):
    files = {"countries.json": COUNTRY_URL, "natural-earth.json": MAP_URL}
    for _, _, code in INDICATORS.values():
        files[f"{code}.zip"] = f"https://api.worldbank.org/v2/en/indicator/{code}?downloadformat=csv"

    def fetch(item):
        filename, url = item
        output = cache / filename
        if output.is_file():
            return
        with urllib.request.urlopen(url, timeout=120) as response:
            payload = response.read()
        partial = output.with_suffix(".tmp")
        partial.write_bytes(payload)
        partial.replace(output)

    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as workers:
        list(workers.map(fetch, files.items()))


def parse_indicator(file, code):
    with zipfile.ZipFile(file) as archive:
        filename = next(name for name in archive.namelist() if name.startswith("API_"))
        reader = csv.reader(io.StringIO(archive.read(filename).decode("utf-8-sig")))
        updated = None
        for row in reader:
            if row and row[0] == "Last Updated Date":
                updated = row[1]
            if row and row[0] == "Country Name":
                header = row
                break
        if not updated:
            raise ValueError(f"Missing update date in {file.name}")
        indices = [header.index(str(year)) for year in YEARS]
        values = {}
        for row in reader:
            if not row:
                continue
            assert row[3] == code
            series = []
            for index in indices:
                if row[index] == "":
                    series.append(None)
                else:
                    num = float(row[index])
                    if not math.isfinite(num):
                        raise ValueError(f"Invalid value in {row[1]} {code}")
                    series.append(int(num) if num.is_integer() else num)
            values[row[1]] = series
    return updated, values


def make_atlas(cache):
    page, metadata = json.loads((cache / "countries.json").read_bytes())
    if page["pages"] != 1:
        raise ValueError("Country metadata response is incomplete")
    countries = {
        row["id"]: {"id": row["id"], "iso2": row["iso2Code"], "name": row["name"],
                    "region": row["region"]["value"], "series": {}}
        for row in metadata if row["region"]["id"] != "NA"
    }
    indicators = {}
    for key, (name, unit, code) in INDICATORS.items():
        updated, records = parse_indicator(cache / f"{code}.zip", code)
        indicators[key] = {"name": name, "unit": unit, "code": code, "sourceUpdated": updated,
                           "url": f"https://data.worldbank.org/indicator/{code}"}
        for country in countries.values():
            country["series"][key] = records.get(country["id"], [None] * len(YEARS))
    dates = sorted({entry["sourceUpdated"] for entry in indicators.values()})
    return {"years": YEARS, "countries": sorted(countries.values(), key=lambda c: c["id"]),
            "indicators": indicators, "sourceUpdated": " / ".join(dates)}


def equal_earth(longitude, latitude):
    """Equal Earth projection (Šavrič, Patterson & Jenny, 2019); central meridian 0°."""
    a1, a2, a3, a4 = 1.340264, -0.081106, 0.000893, 0.003796
    theta = math.asin(math.sqrt(3) / 2 * math.sin(math.radians(latitude)))
    y = theta * (a1 + a2 * theta**2 + a3 * theta**6 + a4 * theta**8)
    slope = a1 + 3 * a2 * theta**2 + 7 * a3 * theta**6 + 9 * a4 * theta**8
    x = 2 * math.sqrt(3) * math.radians(longitude) * math.cos(theta) / (3 * slope)
    return [round(500 + 181 * x, 2), round(250 - 181 * y, 2)]


def path(points, closed=False):
    xy = [equal_earth(*p[:2]) for p in points]
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in xy) + ("Z" if closed else "")


def make_map(cache):
    raw = json.loads((cache / "natural-earth.json").read_bytes())
    features = []
    for item in raw["features"]:
        props = item["properties"]
        # Natural Earth's political IDs and the World Bank's economy IDs occasionally differ.
        iso = props["ISO_A3_EH"]
        if iso == "-99":
            iso = {"KOS": "XKX"}.get(props["ADM0_A3"], props["ADM0_A3"])
        geometry = item["geometry"]
        polys = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        features.append({
            "id": iso, "name": props.get("NAME_ZH") or props["ADMIN"],
            "path": "".join(path(ring, closed=True) for poly in polys for ring in poly),
            "center": equal_earth(props["LABEL_X"], props["LABEL_Y"])
        })
    longitude = range(-180, 181, 3)
    latitude = range(-90, 91, 3)
    grid = "".join(path([(lon, lat) for lat in latitude]) for lon in range(-150, 151, 30))
    grid += "".join(path([(lon, lat) for lon in longitude]) for lat in range(-60, 61, 30))
    frame = [(-180, lat) for lat in latitude] + [(lon, 90) for lon in longitude]
    frame += [(180, lat) for lat in reversed(latitude)] + [(lon, -90) for lon in reversed(longitude)]
    return {"width": 1000, "height": 500, "projection": "Equal Earth", "features": features,
            "graticule": grid, "outline": path(frame, closed=True)}


def build(cache):
    fetch_files(cache)
    datasets = {"atlas": make_atlas(cache), "map": make_map(cache)}
    output = ROOT / "public" / "data"
    output.mkdir(parents=True, exist_ok=True)
    for name, data in datasets.items():
        encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        partial = output / f"{name}.tmp"
        partial.write_text(encoded, encoding="utf-8")
        partial.replace(output / f"{name}.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Use or populate a directory of original source downloads")
    args = parser.parse_args()
    if args.cache:
        build(args.cache)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            build(Path(tmp))
