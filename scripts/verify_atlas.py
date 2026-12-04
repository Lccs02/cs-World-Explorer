"""Check bundled atlas files locally; compare every cell to the World Bank JSON API with --online."""

import argparse
import json
import math
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "public" / "data"


def load(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def verify():
    atlas, geometry = load("atlas"), load("map")
    years, indicators, countries = atlas["years"], atlas["indicators"], atlas["countries"]
    assert years == list(range(2000, 2024))
    assert {"gdp", "population", "gdpPerCapita", "urban", "life", "industry", "research"} == indicators.keys()
    ids = {country["id"] for country in countries}
    assert len(ids) == len(countries) and {"CHN", "JPN", "DEU", "USA", "SGP", "BRA"} <= ids
    assert not {"WLD", "AFE", "EAS", "EUU"} & ids
    for country in countries:
        assert country["region"] and country["name"] and len(country["id"]) == 3
        assert set(country["series"]) == indicators.keys()
        for key, values in country["series"].items():
            assert len(values) == len(years)
            assert all(value is None or math.isfinite(value) for value in values)
            if key in {"urban", "research"}:
                assert all(value is None or 0 <= value <= 100 for value in values)
            if key == "population":
                assert all(value is None or (type(value) is int and value > 0) for value in values)
    features = geometry["features"]
    geo_ids = {feature["id"] for feature in features}
    assert len(geo_ids) == len(features) and len(geo_ids & ids) > 160
    for feature in features:
        assert feature["path"].startswith("M") and feature["path"].endswith("Z")
        x, y = feature["center"]
        assert 0 <= x <= geometry["width"] and 0 <= y <= geometry["height"]
    assert geometry["outline"].startswith("M") and geometry["graticule"].startswith("M")
    count = sum(value is not None for country in countries for values in country["series"].values() for value in values)
    print(f"{len(countries)} economies, {len(geo_ids)} map features, {len(geo_ids & ids)} shared identifiers, "
          f"{len(years)} years, {len(indicators)} indicators, {count} reported values.")
    return atlas


def verify_online(atlas):
    years = atlas["years"]
    params = f"format=json&per_page=20000&date={years[0]}:{years[-1]}"

    def verify_indicator(item):
        key, indicator = item
        url = f"https://api.worldbank.org/v2/country/all/indicator/{indicator['code']}?{params}"
        try:
            response = urllib.request.urlopen(url, timeout=120)
        except urllib.error.HTTPError as exc:
            if exc.code not in {502, 503, 504}:
                raise
            # The API can still serve its full-series representation during a date-filter timeout.
            response = urllib.request.urlopen(url.split("&date=")[0], timeout=120)
        with response:
            page, rows = json.load(response)
        if page["lastupdated"] != indicator["sourceUpdated"]:
            raise ValueError(f"{key} source revision changed to {page['lastupdated']}. Rebuild or use the saved snapshot.")
        assert page["pages"] == 1 and str(page["sourceid"]) == "2"
        lookup = {(row["countryiso3code"], int(row["date"])): row["value"] for row in rows}
        n = 0
        for country in atlas["countries"]:
            for year, value in zip(years, country["series"][key]):
                upstream = lookup[(country["id"], year)]
                assert value == upstream or (value is not None and upstream is not None
                                             and math.isclose(value, upstream, rel_tol=1e-13)), (key, country["id"], year)
                n += 1
        return key, n

    with ThreadPoolExecutor(max_workers=4) as workers:
        for key, count in workers.map(verify_indicator, atlas["indicators"].items()):
            print(f"{key}: {count} cells match the official JSON response")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    data = verify()
    if args.online:
        verify_online(data)
