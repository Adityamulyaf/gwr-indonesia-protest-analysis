"""Population per kab/kota (Dukcapil, Kepmendagri 300.2.2-2138/2025) keyed by BPS code.

Source file (MIT, cahyadsn/wilayah, db/wilayah_penduduk.sql) is parsed as text and
never executed. Kemendagri codes are matched to BPS codes through the PUM codes in
the SIG BPS 2025-I master, never by name.

Run from the repo root: python -m scripts.prepare_population
"""
import hashlib
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/indicators/kemendagri_2025/wilayah_penduduk.sql"
MASTER = ROOT / "data/spatial/bps_2025_1/master.csv"
OUTPUT = ROOT / "data/processed/population_kabkota.csv"
URL = "https://raw.githubusercontent.com/cahyadsn/wilayah/master/db/wilayah_penduduk.sql"
ROW = re.compile(r"\('(\d{2}\.\d{2})','([^']*)','(\d+)','(\d+)','(\d+)'\)")


def main():
    if not SOURCE.exists():
        import requests
        SOURCE.parent.mkdir(parents=True, exist_ok=True)
        response = requests.get(URL, timeout=120)
        response.raise_for_status()
        SOURCE.write_bytes(response.content)
    text = SOURCE.read_text(encoding="utf-8")
    rows = ROW.findall(text)
    pop = pd.DataFrame(rows, columns=["kode_pum", "nama_kemendagri", "pria", "wanita", "penduduk"])
    pop[["pria", "wanita", "penduduk"]] = pop[["pria", "wanita", "penduduk"]].astype(int)
    if len(pop) != 514 or not pop.kode_pum.is_unique:
        raise ValueError(f"Data penduduk tidak lengkap: {len(pop)} baris")
    if not (pop.pria + pop.wanita).eq(pop.penduduk).all():
        raise ValueError("Pria + wanita tidak sama dengan total")

    master = pd.read_csv(MASTER, dtype=str)
    # SIG BPS abbreviates PUM codes ending in .10/.20 to .1/.2 (see prepare_big_sep2023).
    master["kode_pum"] = master.kode_pum.str.replace(r"^(\d{2}\.\d)$", r"\g<1>0", regex=True)
    merged = master.merge(pop, on="kode_pum", how="outer", validate="one_to_one", indicator=True)
    if not merged._merge.eq("both").all():
        bad = merged.loc[merged._merge.ne("both"), ["kode_bps", "kode_pum", "nama_bps", "nama_kemendagri"]]
        raise ValueError(f"Kode tidak cocok:\n{bad}")
    # Name check as corroboration only: compare after stripping the KAB./KOTA prefix.
    def core(name):
        name = re.sub(r"^(kab\.?|kabupaten|kota( administrasi| adm\.?)?)\s+", "", name.strip().lower())
        return re.sub(r"[^a-z]", "", name)
    mismatch = merged.loc[merged.nama_bps.map(core) != merged.nama_kemendagri.map(core),
                          ["kode_bps", "nama_bps", "nama_kemendagri"]]
    out = (merged.rename(columns={"kode_bps": "bps_kabkota"})
           [["bps_kabkota", "bps_provinsi", "kode_pum", "nama_bps", "nama_kemendagri",
             "pria", "wanita", "penduduk"]].sort_values("bps_kabkota"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUTPUT, index=False)
    meta = {"source_url": URL, "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "reference": "Kepmendagri No 300.2.2-2138 Tahun 2025; data Dukcapil Desember 2024",
            "rows": len(out), "total_penduduk": int(out.penduduk.sum()),
            "name_mismatches_for_review": mismatch.to_dict(orient="records")}
    OUTPUT.with_suffix(".json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(out)} kab/kota, total {out.penduduk.sum():,} jiwa, beda nama: {len(mismatch)}")
    if len(mismatch):
        print(mismatch.to_string(index=False))


if __name__ == "__main__":
    main()
