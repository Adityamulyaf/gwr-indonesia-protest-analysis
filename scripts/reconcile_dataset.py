"""Reconcile local 3C, reacquired inputs and tracked baseline evidence by BPS code."""
import argparse
import hashlib
import json
import io
import re
import subprocess
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod

from scripts.prepare_population import ROW

ROOT = Path(__file__).resolve().parents[1]
KEY = "bps_kabkota"
BASELINE = "ec274e1"  # Protests-only group baseline
Y_TOTALS = {"y_conservative": 3165, "y_ambiguity_resolved": 3953,
            "y_enhanced": 4283, "y_permissive": 4391}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def keyed(frame, key=KEY, expected=None):
    codes = frame[key].astype("string")
    if not codes.str.fullmatch(r"\d{4}").fillna(False).all() or codes.duplicated().any():
        raise ValueError(f"Invalid or duplicate {key}")
    result = frame.assign(**{key: codes}).set_index(key).sort_index()
    if expected is not None and set(result.index) != set(expected):
        raise ValueError(f"Code set mismatch in {key}")
    return result


def cells(body, variable, category, codes):
    if (body["status"] != "OK" or body["data-availability"] != "available"
            or [str(v["val"]) for v in body["var"]] != [str(variable)]
            or {"val": 124, "label": "2024"} not in body["tahun"]
            or str(category) not in {str(v["val"]) for v in body["turvar"]}):
        raise ValueError(f"Wrong BPS table, year or category for {variable}/{category}")
    keys = [str(item["val"]) for item in body["vervar"]]
    if len(set(keys)) != len(keys):
        raise ValueError("Duplicate BPS source key")
    values = pd.Series({code: body["datacontent"].get(f"{code}{variable}{category}1240")
                        for code in keys}, dtype=float)
    return values.reindex(codes)


def read_table(path):
    text = path.read_text("utf-8")
    if path.suffix == ".html":
        for match in re.finditer(r"self\.__next_f\.push\((.+?)\)</script>", text, flags=re.S):
            chunk = json.loads(match[1])[-1]
            if isinstance(chunk, str) and '{"status":"OK","data-availability"' in chunk:
                offset = chunk.index('{"status":"OK","data-availability"')
                return json.JSONDecoder().raw_decode(chunk[offset:])[0]
    else:
        for line in text.splitlines():
            if line.startswith('1:{"status":true,"response":'):
                return json.loads(line[2:])["response"]
    raise ValueError(f"No BPS table in {path}")


def run(backup, raw, out):
    files = {}
    def source(name, path):
        files[name] = {"path": str(path), "sha256": digest(path)}
        return path

    def csv(name, path):
        return pd.read_csv(source(name, path), dtype={KEY: str, "bps_provinsi": str,
                                                       "kode_pum": str, "kode_bps": str})

    data = backup / "data"
    master = keyed(csv("sig_bps", data / "spatial/bps_2025_1/master.csv"), "kode_bps")
    if len(master) != 514 or master.bps_provinsi.nunique() != 38:
        raise ValueError("SIG master coverage")
    table = keyed(csv("3c", data / "processed/model_dataset/v1/master.csv"), expected=master.index)
    # The 3C master counts Protests only, so compare it with the Protests-only baseline
    # tables at BASELINE, not with results/ (now Protests + Violent demonstration).
    blob = subprocess.run(["git", "show", f"{BASELINE}:results/tables/06_lisa.csv"], cwd=ROOT,
                          capture_output=True, check=True).stdout
    files["lisa"] = {"path": f"{BASELINE}:results/tables/06_lisa.csv",
                     "sha256": hashlib.sha256(blob).hexdigest()}
    lisa = keyed(pd.read_csv(io.BytesIO(blob), dtype={KEY: str, "bps_provinsi": str}),
                 expected=master.index)
    geo = keyed(gpd.read_file(source("geometry", data / "spatial/big_sep2023/kabkota_analysis.gpkg"),
                              layer="kabkota"), expected=master.index)
    for frame in (lisa, geo, master):
        if not (table.nama_kabkota.eq(frame.nama_bps).all()
                and table.bps_provinsi.eq(frame.bps_provinsi).all()):
            raise ValueError("Inconsistent region names/provinces")
    if not (table.y_enhanced.eq(lisa.y).all() and table[list(Y_TOTALS)].sum().to_dict() == Y_TOTALS
            and table.population_2024.sum() == 281603799 and not table.isna().any().any()):
        raise ValueError("3C totals or enhanced baseline mismatch")
    table = table.rename(columns={"longitude":"longitude_3c","latitude":"latitude_3c",
                                  "population_2024":"population_bps_jun2024",
                                  "poverty_pct_2024":"poverty_pct_2024_publication",
                                  "mean_years_schooling_2023":"rls_2023"})
    sql = source("dukcapil_sql", raw / "dukcapil/wilayah_penduduk.sql")
    dukmeta = json.loads(source("dukcapil_provenance", raw / "dukcapil/provenance.json").read_text("utf-8-sig"))
    if digest(sql) != dukmeta["sha256"].lower():
        raise ValueError("Dukcapil hash mismatch")
    pop = pd.DataFrame(ROW.findall(sql.read_text("utf-8")),
                       columns=["kode_pum","nama_dukcapil","male","female","total"]).set_index("kode_pum")
    pum = master.kode_pum.str.replace(r"^(\d{2}\.\d)$", r"\g<1>0", regex=True)
    if not (pop.index.is_unique and pum.is_unique and set(pum) == set(pop.index)
            and (pop.male.astype(int) + pop.female.astype(int)).eq(pop.total.astype(int)).all()):
        raise ValueError("Dukcapil crosswalk or totals mismatch")
    table["kode_pum"] = pum
    table["nama_dukcapil"] = pum.map(pop.nama_dukcapil)
    table["population_dukcapil_des2024"] = pum.map(pop.total.astype(int))
    table["delta_population_duk_minus_bps"] = table.population_dukcapil_des2024 - table.population_bps_jun2024
    table["rate_baseline_published"] = lisa.laju_per_100rb
    table["rate_dukcapil_rebuilt"] = table.y_enhanced * 100000 / table.population_dukcapil_des2024

    info = {}
    for var, col, cat in [(621,"poverty_pct_2024_web",0),(415,"rls_2024",0),(2824,"tpt_pct_2024",585),
                          (416,"expenditure_2024_thousand_rp",0),(413,"ipm_2024",0),(2790,"youth_pct_2024",23)]:
        path = raw / f"bps/{var}.response"
        if not path.exists() and path.with_suffix(".html").exists():
            path = path.with_suffix(".html")
        if var == 413 and not path.exists():
            table[col] = np.nan
            info[col] = {"status":"source unavailable"}
            continue
        meta = json.loads(source(f"metadata_{var}",path.with_suffix(".meta.json")).read_text("utf-8"))
        body = read_table(source(str(var),path))
        values = cells(body, var, cat, table.index)
        if var == 2790:
            youth = cells(body,var,27,table.index) + cells(body,var,28,table.index)
            if (values.dropna() <= 0).any():
                raise ValueError("Invalid age denominator")
            values = youth * 100 / values
        table[col] = values
        info[col] = {**meta, "last_update": body.get("last_update"), "var": var,
                     "categories": [cat,27,28] if var == 2790 else [cat], "label":body["var"][0]["label"],
                     "missing": values.index[values.isna()].tolist()}

    projected = geo.to_crs(6933)
    remote = projected.representative_point().to_crs(4326)
    table["longitude_remote_rebuilt"], table["latitude_remote_rebuilt"] = remote.x, remote.y
    geod = Geod(ellps="WGS84")
    table["point_distance_km"] = geod.inv(table.longitude_3c, table.latitude_3c, remote.x, remote.y)[2] / 1000
    table["area_km2"] = projected.area / 1e6
    table["log_kepadatan"] = np.log(table.population_dukcapil_des2024 / table.area_km2)
    table["log_pengeluaran"] = np.log(table.expenditure_2024_thousand_rp)
    capitals = keyed(csv("capitals", ROOT / "research/variable_selection/ibukota_provinsi.csv"))
    if (len(capitals) != 38 or capitals.bps_provinsi.nunique() != 38
            or not capitals.bps_provinsi.eq(master.bps_provinsi.reindex(capitals.index)).all()):
        raise ValueError("Capital list mismatch")
    table["ibukota_prov"] = table.index.isin(capitals.index).astype(int)
    stats = pd.read_csv(source("baseline_distribution", ROOT / "results/tables/06_descriptive.csv"),index_col=0)
    mappings = {"p_miskin":"poverty_pct_2024_web","rls":"rls_2024","tpt":"tpt_pct_2024",
                "log_pengeluaran":"log_pengeluaran","p_muda":"youth_pct_2024",
                "ibukota_prov":"ibukota_prov","log_kepadatan":"log_kepadatan"}
    checks = {}
    for baseline, column in mappings.items():
        computed = table[column].describe().reindex(stats.columns)
        delta = (computed - stats.loc[baseline]).abs()
        checks[column] = delta.index[(delta > .000500001) | delta.isna()].tolist()
    diff = table.delta_population_duk_minus_bps
    report = {"rows":len(table),"columns":len(table.columns)+1,"provinces":int(table.bps_provinsi.nunique()),
              "y_totals":Y_TOTALS,"matched_y_enhanced":len(lisa),"missing":table.isna().sum().to_dict(),
              "dukcapil_total":int(table.population_dukcapil_des2024.sum()),
              "bps_total":int(table.population_bps_jun2024.sum()),"population_difference":int(diff.sum()),
              "population_min_max":[[idx,int(diff[idx])] for idx in (diff.idxmin(),diff.idxmax())],
              "population_above_below_equal":[int((diff>0).sum()),int((diff<0).sum()),int((diff==0).sum())],
              "evaluable_positive_rates":int((lisa.y>0).sum()),
              "rate_mismatches":int((~np.isclose(table.rate_dukcapil_rebuilt,lisa.laju_per_100rb,atol=1e-10,rtol=0)).sum()),
              "poverty_different":int((table.poverty_pct_2024_web.sub(table.poverty_pct_2024_publication).abs()>1e-8).sum()),
              "depok_tpt":float(table.loc["3276","tpt_pct_2024"]),
              "points_different_over_1m":int((table.point_distance_km>.001).sum()),
              "max_point_shift_km":float(table.point_distance_km.max()),
              "max_point_shift_code":table.point_distance_km.idxmax(),
              "baseline_descriptive_mismatches":checks,"indicators":info,
              "original_remote_input_hashes_available":False,"inputs":files}
    if np.isinf(table.select_dtypes("number")).any().any():
        raise ValueError("Nonfinite numeric output")
    out.mkdir(exist_ok=True, parents=True)
    # A new edition requires a new output directory when the content changes.
    csv_bytes = table.to_csv(index_label=KEY,lineterminator="\n").encode("utf8")
    report["csv_sha256"] = hashlib.sha256(csv_bytes).hexdigest()
    artifacts = {out/"crosswalk.csv":csv_bytes, out/"validation.json":json.dumps(
        report, ensure_ascii=False, indent=2, allow_nan=False).encode("utf8")}
    for path, content in artifacts.items():
        if path.exists() and path.read_bytes() != content:
            raise FileExistsError(f"Use a new output directory: {path}")
    for path, content in artifacts.items():
        if not path.exists():
            with path.open("xb") as stream:
                stream.write(content)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("backup",type=Path)
    parser.add_argument("--raw",type=Path,default=ROOT/"data/raw/reconciliation")
    parser.add_argument("--out",type=Path,default=ROOT/"data/processed/reconciliation/v2")
    args = parser.parse_args()
    result = run(args.backup.resolve(),args.raw.resolve(),args.out.resolve())
    print(json.dumps({k:v for k,v in result.items() if k not in {"inputs","indicators","missing"}},indent=2))
