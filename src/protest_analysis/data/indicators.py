"""Build socioeconomic indicators from the public BPS table responses and PDF tables."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RAW = ROOT / "data/raw/indicators/bps_3b"
OUT = ROOT / "data/processed/indicators/v1"
BPS = ROOT / "data/spatial/bps_2025_1"
POP, POV, RLS = "population_2024", "poverty_pct_2024", "mean_years_schooling_2023"
PDF = {
    POV: ("poverty", 23, 40, "Tabel 2", "Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2024",
          "2024-11-29", "Susenas Maret 2024", "persen", "Persentase penduduk di bawah garis kemiskinan",
          "https://www.bps.go.id/id/publication/2024/11/29/d2848c3990f081182125a416/data-dan-informasi-kemiskinan-kabupaten-kota-tahun-2024.html"),
    RLS: ("ipm", 162, 177, "Lampiran 2", "Indeks Pembangunan Manusia 2023",
          "2024-05-13", "2023", "tahun", "Rata-rata tahun pendidikan formal penduduk usia 25+",
          "https://www.bps.go.id/id/publication/2024/05/13/8f77e73a66a6f484c655985a/indeks-pembangunan-manusia-2023.html"),
}
# Same-code names in the national population tables and SIG BPS. Sitaro is
# the abbreviated source label of the district, within Sulawesi Utara.
ALIASES = {
    ("12", "TOBASAMOSIR"): "1206", ("12", "TOBASAMOSIRTOBA"): "1206",
    ("12", "KOTAPADANGSIDIMPUAN"): "1277",
    ("71", "KEPULAUANSITARO"): "7108", ("71", "SIAUTAGULANDANGBIARO"): "7108",
    ("73", "KOTAMAKASAR"): "7371", ("76", "MAMUJUUTARAPASANGKAYU"): "7605",
    ("81", "MALUKUTENGGARABARAT"): "8101", ("81", "MALUKUTENGGARABARATKEPULAUANTANIMBAR"): "8101",
}
OLD_PARENTS = {"91": {"91", "92"}, "94": {"94", "95", "96", "97"}}
TERMS = "https://ppid.bps.go.id/app/konten/0000/Layanan-BPS.html"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def namekey(name):
    name = re.sub(r"^KAB(?:UPATEN)?\.?\s+", "", name.upper())
    return re.sub("[^A-Z0-9]", "", name.replace("ADM. ", "").replace("KEP. ", "KEPULAUAN "))


def match_name(master, province, label, historical=False):
    parents = OLD_PARENTS.get(province, {province}) if historical else {province}
    subset = master[master.bps_provinsi.isin(parents)]
    key = namekey(label)
    alias = ALIASES.get((province, key))
    mask = subset.bps_kabkota.eq(alias) if alias else subset.nama_kabkota.map(namekey).eq(key)
    codes = subset.loc[mask, "bps_kabkota"].tolist()
    if len(codes) != 1:
        raise ValueError(f"Identitas ambigu/asing: {province}, {label}: {codes}")
    return codes[0]


def number(raw, unit):
    if raw is None or str(raw).strip() in {"", "-", "–", "...", "NA", "N/A"}:
        return None
    value = str(raw).strip()
    if not re.fullmatch(r"-?(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d+)?", value):
        raise ValueError(f"Format angka: {value}")
    result = Decimal(value.replace(".", "").replace(",", "."))
    if unit in {"jiwa", "ribu jiwa"}:
        result *= 1000 if unit == "ribu jiwa" else 1
        if result != result.to_integral_value() or result <= 0:
            raise ValueError("Jumlah penduduk tidak valid")
        return int(result)
    if unit not in {"persen", "tahun"} or not 0 <= result <= (100 if unit == "persen" else 30):
        raise ValueError(f"Satuan atau rentang tidak wajar: {result} {unit}")
    return float(result)


def join_indicator(master, frame, indicator):
    if not frame.bps_kabkota.map(lambda c: isinstance(c,str) and re.fullmatch(r"\d{4}",c) is not None).all():
        raise ValueError("Kode BPS harus teks empat digit")
    if not frame.bps_kabkota.isin(master.bps_kabkota).all():
        raise ValueError("Kode asing/agregat")
    return master.merge(frame[["bps_kabkota", indicator]], on="bps_kabkota", how="left",
                        validate="one_to_one")


def extract_pdf(master, indicator, exe):
    tag, first, last, *_ = PDF[indicator]
    with TemporaryDirectory() as tmp:
        out = Path(tmp) / "table.txt"
        subprocess.run([exe, "-enc", "UTF-8", "-table", "-nodiag", "-f", str(first),
                        "-l", str(last), str(RAW / (tag+".pdf")), str(out)], check=True)
        pages = out.read_text(encoding="utf8").split("\f")
    provs = {namekey(r.nama_provinsi): r.bps_provinsi for r in master.itertuples()}
    provs["BANGKABELITUNG"] = "19"
    province = None
    records = []
    pending = []
    for page, content in enumerate(pages, first):
        lines = [s.strip() for s in content.splitlines() if s.strip()]
        for i, line in enumerate(lines):
            fields = re.split(r"\s+(?=[\d.]+,\d+\s)", line, maxsplit=1)
            if len(fields) != 2:
                continue
            name, tail = fields
            values = tail.split()
            if not re.fullmatch(r"\d+,\d+|[\d.]+,\d+", values[0]):
                continue
            if len(values) != (5 if indicator == POV else 6):
                raise ValueError(f"Baris ambigu pada halaman PDF {page}: {line}")
            if name.isupper():
                if name == "INDONESIA":
                    continue
                province = provs[namekey(name)]
                if indicator == POV:  # Poverty prints the parent AFTER its districts.
                    for row in pending:
                        row["prov_source"] = province
                    records.extend(pending)
                    pending = []
                continue
            raw_name = re.sub(r"^\d+\s+", "", name)
            if raw_name in {"Ogan Komering Ulu", "Bolaang Mongondow"} and lines[i+1] in {"Utara", "Timur", "Selatan"}:
                raw_name += " " + lines[i+1]
            if raw_name == "Penukal Abab Lematang" and lines[i+1] == "Ilir":
                raw_name += " Ilir"
            if raw_name == "Pangkajene dan Kepu-" and lines[i+1] == "lauan":
                raw_name = "Pangkajene dan Kepulauan"
            raw = values[1 if indicator == POV else 2]
            row = dict(label_source=raw_name, prov_source=province, page_pdf=page,
                       raw_line=line, raw_value=raw)
            row[indicator] = number(raw, "persen" if indicator == POV else "tahun")
            (pending if indicator == POV else records).append(row)
    if pending or len(records) != 514:
        raise ValueError(f"Rekonsiliasi baris PDF gagal: {len(records)}, tertunda {len(pending)}")
    for row in records:
        row["bps_kabkota"] = match_name(master, row["prov_source"], row["label_source"],
                                        historical=indicator == RLS)
    return pd.DataFrame(records)


def population(master):
    components, manifests, audit = [], [], []
    for sex, var in [("male",2791), ("female",2792)]:
        path = RAW / (sex+".response")
        payload = next(json.loads(line[2:])["response"] for line in path.read_text(encoding="utf8").splitlines()
                       if line.startswith('1:{"status":true,"response":'))
        if (payload["tahun"] != [{"val":124,"label":"2024"}] or payload["var"][0]["val"] != var
                or {"val":23,"label":"TOTAL"} not in payload["turvar"]
                or payload["turtahun"] != [{"val":0,"label":"Tahun"}]):
            raise ValueError("Dimensi tabel berubah")
        rows = {}
        extras = []
        for area in payload["vervar"]:
            code, label = str(area["val"]), area["label"]
            raw = payload["datacontent"].get(f"{code}{var}231240")
            if code.endswith("00") or code == "9999":
                if not label.startswith("<b>"):
                    raise ValueError(f"Sumber mengubah identitas subtotal {code}")
                continue
            dest = match_name(master, code[:2], label, historical=True)
            record = dict(source_code=code,label_source=label,bps_kabkota=dest,raw_value=raw,
                          sex=sex, value=number(raw,"jiwa"))
            if code == dest:
                if dest in rows:
                    raise ValueError(f"Duplikat: {dest}")
                rows[dest] = record
            elif code[:2] in OLD_PARENTS and dest[:2] in OLD_PARENTS[code[:2]]:
                extras.append(record)
            else:
                raise ValueError(f"Kode asing {code} {label}")
        for old in extras:
            if old["value"] != rows[old["bps_kabkota"]]["value"]:
                raise ValueError("Nilai kode lama dan baru Papua berbeda")
        audit.extend([*rows.values(),*extras])
        component = pd.Series({code:r["value"] for code,r in rows.items()}, name=sex)
        national = payload["datacontent"][f"9999{var}231240"]
        if component.sum() != national:
            raise ValueError(f"Jumlah {sex} berbeda dari BPS nasional ({national})")
        components.append(component)
        meta = json.loads((RAW/(sex+".meta.json")).read_text())
        manifests.append(dict(**meta, file=path.name, sha256=digest(path),
                              title=payload["var"][0]["label"].strip(), updated=payload["last_update"],
                              periode="Juni 2024",unit="jiwa",publisher="BPS RI",terms=TERMS,
                              published=None, publication_date_status="Hanya tanggal pembaruan tercantum",
                              definition="Proyeksi SP2020, total seluruh umur per jenis kelamin",
                              table_id=var, source_district_rows=len(rows)+len(extras),
                              superseded_codes=len(extras),aggregate_rows=len(payload["vervar"])-len(rows)-len(extras)))
    both = pd.concat(components, axis=1).rename_axis("bps_kabkota").reset_index()
    both[POP] = both.male + both.female
    return both, pd.DataFrame(audit), manifests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdftotext", default=shutil.which("pdftotext") or
                        "C:/Program Files/Git/mingw64/bin/pdftotext.exe")
    args = parser.parse_args()
    master_path = BPS/"master.csv"
    if digest(master_path) != json.loads((BPS/"provenance.json").read_text())["master_sha256"]:
        raise ValueError("Hash master berbeda")
    master = pd.read_csv(master_path,dtype=str).rename(columns={"kode_bps":"bps_kabkota",
                         "nama_bps":"nama_kabkota"})[["bps_kabkota","bps_provinsi","nama_kabkota"]]
    provinces = {r["kode_bps"]:r["nama_bps"] for r in json.loads((BPS/"provinces.json").read_text())}
    master["nama_provinsi"] = master.bps_provinsi.map(provinces)
    pop, rawpop, manifest = population(master)
    frames = {POP:pop}
    for indicator, spec in PDF.items():
        tag, first, last, table, title, published, period, unit, definition, url = spec
        frames[indicator] = extract_pdf(master,indicator,args.pdftotext)
        source = RAW/(tag+".pdf")
        catalog = (RAW/(tag+"_catalog.html")).read_text(encoding="utf8")
        download = re.search(r'https://webapi\.bps\.go\.id/download\.php\?f=[\w=%.-]+',catalog)[0]
        manifest.append(dict(file=source.name,sha256=digest(source),title=title,publisher="BPS RI",
                             url=url,download_url=download,published=published,periode=period,unit=unit,
                             definition=definition,table=table,pages=[first,last],terms=TERMS,
                             downloaded=datetime.fromtimestamp(source.stat().st_mtime,timezone.utc).isoformat()))
    x = master.copy()
    stats = {}
    for key, frame in frames.items():
        x = join_indicator(x,frame,key)
        col = x[key]
        stats[key] = dict(rows=len(frame),valid=int(col.count()),missing=int(col.isna().sum()),
                          unique_codes=frame.bps_kabkota.nunique(),missing_codes=x.bps_kabkota[col.isna()].tolist(),
                          matched_codes=int(frame.bps_kabkota.isin(master.bps_kabkota).sum()),
                          foreign_codes=sorted(set(frame.bps_kabkota)-set(master.bps_kabkota)),
                          duplicates=int(frame.bps_kabkota.duplicated().sum()),mean=col.mean(),
                          median=col.median(),sd_sample=col.std(),minimum=float(col.min()),maximum=float(col.max()))
    stats["complete"] = len(x.dropna())
    if len(master)!=514 or len(provinces)!=38 or master.nama_provinsi.isna().any():
        raise ValueError("Master wilayah berubah")
    stats["master_sha256"] = digest(master_path)
    stats["province_sha256"] = digest(BPS/"provinces.json")
    stats["references"] = {c:x.set_index("bps_kabkota").at[c,k].item() for c,k in
                           [("3201",POV),("3271",RLS),("1101",POP)]}
    OUT.mkdir(exist_ok=True,parents=True)
    for key, frame in frames.items():
        frame.to_csv(OUT/(key+".csv"),index=False)
    rawpop.to_csv(OUT/"population_source_rows.csv",index=False)
    x.to_csv(OUT/"X.csv",index=False)
    x.groupby(["bps_provinsi","nama_provinsi"])[list(frames)].count().to_csv(OUT/"province_valid.csv")
    x.loc[x[list(frames)].isna().any(axis=1)].to_csv(OUT/"missing.csv",index=False)
    dictionary = [
        ("bps_kabkota","teks 4 digit","Identitas kabupaten/kota master SIG BPS 2025-I"),
        ("bps_provinsi","teks 2 digit","Induk administratif master SIG BPS 2025-I"),
        ("nama_kabkota","teks","Nama kabupaten/kota master"),
        ("nama_provinsi","teks","Nama provinsi master"),
        (POP,"jiwa","Proyeksi SP2020 pertengahan 2024. Jumlah total semua umur laki-laki dan perempuan"),
        (POV,"persen","Penduduk di bawah garis kemiskinan menurut Susenas Maret 2024"),
        (RLS,"tahun","Rata-rata lama sekolah penduduk usia 25 tahun ke atas pada 2023")]
    pd.DataFrame(dictionary,columns=["column","unit","definition"]).to_csv(OUT/"dictionary.csv",index=False)
    for name, obj in [("manifest",manifest),("validation",stats)]:
        (OUT/(name+".json")).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf8")
    print(json.dumps(stats,indent=2))


if __name__ == "__main__":
    main()
