"""Download the BPS 2025-I code master and the September 2023 BIG kab/kota polygons.

Produces the local layout expected by scripts.prepare_big_sep2023:
- data/spatial/bps_2025_1/{provinces.json, regencies_XX.json, master.csv, provenance.json}
- data/spatial/big_sep2023/{layer.json, ids.json, batch_XXX.geojson, manifest.json}

Run from the repo root: python -m scripts.download_spatial_sources
"""
import hashlib
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/spatial"
BPS_DIR = DATA / "bps_2025_1"
BIG_DIR = DATA / "big_sep2023"

BPS_API = "https://sig.bps.go.id/api/v1/kode-relasi"
BPS_PARAMS = {"periode_bps": "2025_1", "periode_pum": "2025"}
BIG_LAYER = ("https://geoservices.big.go.id/rbi/rest/services/BATASWILAYAH/"
             "Administrasi_AR_KabKota_50K/MapServer/0")
BIG_IDENTIFIER = "TASWIL5000020230907KABKOTA"
OUT_SR = 4326
BATCH = 8


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch(url, params, retries=5):
    for attempt in range(retries):
        try:
            response = requests.get(url, params=params, timeout=180)
            response.raise_for_status()
            return response.content
        except requests.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


def save(path, content):
    path.write_bytes(content)
    return sha256(path)


def download_bps():
    BPS_DIR.mkdir(parents=True, exist_ok=True)
    raw = {}
    raw["provinces.json"] = save(BPS_DIR / "provinces.json", fetch(f"{BPS_API}/provinces", BPS_PARAMS))
    provinces = json.loads((BPS_DIR / "provinces.json").read_text(encoding="utf-8"))
    rows = []
    for province in provinces:
        code = province["kode_bps"]
        name = f"regencies_{code}.json"
        raw[name] = save(BPS_DIR / name, fetch(f"{BPS_API}/regencies/{code}", BPS_PARAMS))
        for regency in json.loads((BPS_DIR / name).read_text(encoding="utf-8")):
            rows.append({key: regency[key] for key in ("kode_bps", "nama_bps", "kode_pum", "nama_pum")}
                        | {"bps_provinsi": code})
    master = pd.DataFrame(rows).sort_values("kode_bps").reset_index(drop=True)
    if len(master) != 514 or not master.kode_bps.is_unique or master.bps_provinsi.nunique() != 38:
        raise ValueError(f"Master BPS tidak lengkap: {len(master)} baris")
    master.to_csv(BPS_DIR / "master.csv", index=False)
    provenance = {"source": BPS_API, "params": BPS_PARAMS,
                  "retrieved": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                  "raw": {name: {"sha256": digest} for name, digest in raw.items()},
                  "master_sha256": sha256(BPS_DIR / "master.csv")}
    (BPS_DIR / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    print(f"BPS: {len(master)} kab/kota, {master.bps_provinsi.nunique()} provinsi")


def download_big():
    BIG_DIR.mkdir(parents=True, exist_ok=True)
    digests = {}
    digests["layer.json"] = save(BIG_DIR / "layer.json", fetch(BIG_LAYER, {"f": "json"}))
    digests["ids.json"] = save(BIG_DIR / "ids.json", fetch(
        f"{BIG_LAYER}/query", {"where": "1=1", "returnIdsOnly": "true", "f": "json"}))
    ids = sorted(json.loads((BIG_DIR / "ids.json").read_bytes())["objectIds"])
    for start in range(0, len(ids), BATCH):
        name = f"batch_{start // BATCH:03d}.geojson"
        path = BIG_DIR / name
        if not path.exists():
            chunk = ids[start:start + BATCH]
            content = fetch(f"{BIG_LAYER}/query", {
                "objectIds": ",".join(map(str, chunk)), "outFields": "*", "outSR": OUT_SR,
                "returnGeometry": "true", "f": "geojson"})
            features = json.loads(content)["features"]
            if len(features) != len(chunk):
                raise ValueError(f"{name}: {len(features)} dari {len(chunk)} fitur")
            path.write_bytes(content)
        digests[name] = sha256(path)
        print(f"BIG: {name} ({min(start + BATCH, len(ids))}/{len(ids)})", flush=True)
    manifest = {"layer": BIG_LAYER, "identifier": BIG_IDENTIFIER, "outSR": OUT_SR,
                "batch_size": BATCH, "features": len(ids),
                "retrieved": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "sha256": digests}
    (BIG_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main():
    download_bps()
    download_big()


if __name__ == "__main__":
    main()
