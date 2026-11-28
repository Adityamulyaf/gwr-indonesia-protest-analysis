"""Download kab/kota indicators from BPS WebAPI (domain 0000) and key them by BPS code.

The API key is read from BPS_API_KEY in .env and never written to disk or logs.
Raw responses are stored under data/raw/indicators/bps_webapi/ with SHA-256 in
the output metadata.

Run from the repo root: python -m scripts.prepare_bps_indicators
"""
import hashlib
import json
import os
import re
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/indicators/bps_webapi"
MASTER = ROOT / "data/spatial/bps_2025_1/master.csv"
OUTPUT = ROOT / "data/processed/bps_indicators_kabkota.csv"
API = "https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000"
YEAR = "2024"
TH_ID = {"2023": 123, "2024": 124, "2025": 125}
# column -> (var_id, turvar value, description)
VARIABLES = {
    "ipm": (413, "0", "[Metode Baru] Indeks Pembangunan Manusia"),
    "rls": (415, "0", "[Metode Baru] Rata-rata Lama Sekolah (tahun)"),
    "pengeluaran_kapita": (416, "0", "[Metode Baru] Pengeluaran per Kapita Disesuaikan (ribu rupiah/orang/tahun)"),
    "p_miskin": (621, "0", "Persentase Penduduk Miskin (P0) Menurut Kabupaten/Kota (%)"),
    "tpt": (2824, "585", "Tingkat Pengangguran Terbuka menurut Kabupaten/Kota, Jumlah (%)"),
}
# Youth share: (15-19 + 20-24) / TOTAL from population projections (SP2020), var 2790.
AGE_VAR, AGE_TOTAL, AGE_YOUTH = 2790, "23", ("27", "28")


def api_key():
    key = os.environ.get("BPS_API_KEY")
    if not key and (ROOT / ".env").exists():
        found = re.search(r"^BPS_API_KEY=(\S+)", (ROOT / ".env").read_text(encoding="utf-8"), re.M)
        key = found.group(1) if found else None
    if not key:
        raise ValueError("BPS_API_KEY tidak ditemukan di environment atau .env")
    return key


def fetch(var, key):
    path = RAW / f"var_{var}_th_{YEAR}.json"
    if not path.exists():
        response = requests.get(f"{API}/var/{var}/th/{TH_ID[YEAR]}/key/{key}/", timeout=180)
        response.raise_for_status()
        body = response.json()
        if body.get("status") != "OK" or body.get("data-availability") != "available":
            raise ValueError(f"Var {var}: data tidak tersedia untuk {YEAR}")
        path.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
    return path


def parse(path, var, turvar):
    body = json.loads(path.read_text(encoding="utf-8"))
    th = TH_ID[YEAR]
    values = {}
    for item in body["vervar"]:
        code = str(item["val"])
        cell = body["datacontent"].get(f"{code}{var}{turvar}{th}0")
        if len(code) == 4 and not code.endswith("00") and code != "9999" and cell is not None:
            values[code] = float(cell)
    return pd.Series(values, dtype=float)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    key = api_key()
    master = pd.read_csv(MASTER, dtype=str)[["kode_bps", "nama_bps", "bps_provinsi"]]
    table = master.rename(columns={"kode_bps": "bps_kabkota"}).set_index("bps_kabkota")
    meta = {"year": YEAR, "variables": {}}
    for column, (var, turvar, label) in VARIABLES.items():
        path = fetch(var, key)
        series = parse(path, var, turvar)
        extra = sorted(set(series.index) - set(table.index))
        table[column] = series.reindex(table.index)
        missing = table.index[table[column].isna()].tolist()
        meta["variables"][column] = {"var_id": var, "turvar": turvar, "label": label,
                                     "raw_file": path.name,
                                     "raw_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                     "missing_codes": missing, "codes_not_in_master": extra}
        print(f"{column:20s} var {var}: {series.size} nilai, hilang {len(missing)}, di luar master {len(extra)}")

    path = fetch(AGE_VAR, key)
    total = parse(path, AGE_VAR, AGE_TOTAL)
    youth = sum(parse(path, AGE_VAR, group) for group in AGE_YOUTH)
    share = (youth / total * 100).reindex(table.index)
    table["p_muda"] = share
    missing = table.index[share.isna()].tolist()
    meta["variables"]["p_muda"] = {"var_id": AGE_VAR, "turvar": [AGE_TOTAL, *AGE_YOUTH],
                                   "label": "Persentase penduduk umur 15-24 tahun (proyeksi SP2020)",
                                   "raw_file": path.name,
                                   "raw_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                                   "missing_codes": missing}
    print(f"{'p_muda':20s} var {AGE_VAR}: hilang {len(missing)}")
    table.reset_index().to_csv(OUTPUT, index=False)
    OUTPUT.with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
