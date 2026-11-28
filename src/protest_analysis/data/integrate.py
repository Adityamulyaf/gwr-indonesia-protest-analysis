"""Integrate the verified BPS, BIG and ACLED regional products."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import geopandas as gpd
import pandas as pd

from .indicators import ROOT, digest

KEY = "bps_kabkota"
IDENTITY = ["bps_provinsi", "nama_kabkota", "nama_provinsi"]
TOTALS = dict(population_2024=281603799, y_conservative=3165, y_ambiguity_resolved=3953,
              y_enhanced=4283, y_permissive=4391)
X = ["population_2024","poverty_pct_2024","mean_years_schooling_2023"]
QUALITY = ["promoted_ambiguity","promoted_alias","candidate_only"]
BASE = ROOT/"data/processed"
OUT = BASE/"model_dataset/v1"


def combine(left, right):
    for frame in (left,right):
        if not frame[KEY].map(lambda v: isinstance(v,str) and len(v)==4 and v.isdigit()).all():
            raise ValueError("Format kode")
        if frame.isna().any().any() or not frame[KEY].is_unique:
            raise ValueError("Missing atau duplikat")
    if set(left[KEY]) != set(right[KEY]):
        raise ValueError("Himpunan kode berbeda")
    shared = [c for c in IDENTITY if c in right and c in left]
    result = left.merge(right,on=[KEY,*shared],how="inner",validate="one_to_one")
    if len(result)!=len(left):
        raise ValueError("Nama atau induk berbeda")
    return result


def coordinates(geo):
    if (geo.crs is None or not geo.geom_type.isin(["Polygon","MultiPolygon"]).all()
            or not geo.geometry.is_valid.all() or geo.geometry.is_empty.any()):
        raise ValueError("Geometri atau CRS")
    projected = geo.to_crs(6933)
    # Use a point on the largest equal-area component to avoid small offshore islands.
    largest = projected.geometry.map(lambda g: max(g.geoms,key=lambda p:p.area)
                                     if g.geom_type=="MultiPolygon" else g)
    rep = gpd.GeoSeries(largest,crs=projected.crs).representative_point().to_crs(4326)
    centroid = projected.centroid.to_crs(4326)
    polygons = geo.to_crs(4326).geometry
    if not polygons.contains(rep).all():
        raise ValueError("Titik utama di luar interior")
    result = geo[[KEY,"bps_provinsi","nama_bps"]].rename(columns={"nama_bps":"nama_kabkota"}).copy()
    for points, prefix in [(rep,""),(centroid,"centroid_")]:
        if not (points.x.between(94,142)&points.y.between(-12,7)).all() or points.duplicated().any():
            raise ValueError("Koordinat tidak wajar atau duplikat")
        result[prefix+"longitude"] = points.x
        result[prefix+"latitude"] = points.y
    result["centroid_interior"] = polygons.contains(centroid)
    result["multipart"] = polygons.geom_type.eq("MultiPolygon")
    result["part_count"] = polygons.map(lambda g: len(g.geoms) if g.geom_type=="MultiPolygon" else 1)
    return result


def reconcile(frame):
    for col, expected in TOTALS.items():
        values=frame[col]
        if values.isna().any() or (values<0).any() or (values%1!=0).any() or values.sum()!=expected:
            raise ValueError("Rekonsiliasi gagal: "+col)


def main():
    paths = dict(x=BASE/"indicators/v1/X.csv", y=BASE/"spatial_allocation/v2/Protests/regional_counts.csv",
                 big=ROOT/"data/spatial/big_sep2023/kabkota_analysis.gpkg",
                 master=ROOT/"data/spatial/bps_2025_1/master.csv", provinces=ROOT/"data/spatial/bps_2025_1/provinces.json",
                 x_metadata=BASE/"indicators/v1/manifest.json", y_metadata=BASE/"spatial_allocation/v2/Protests/reconciliation.json")
    hashes={k:digest(p) for k,p in paths.items()}
    previous=json.loads(paths["y_metadata"].read_text())["hashes"]
    for k, ref in [("big","boundaries"),("master","master"),("provinces","provinces")]:
        if hashes[k]!=previous[ref]:
            raise ValueError("Hash sumber berbeda: "+k)
    master=pd.read_csv(paths["master"],dtype=str).rename(columns={"kode_bps":KEY,"nama_bps":"nama_kabkota"})
    master["nama_provinsi"]=master.bps_provinsi.map({r["kode_bps"]:r["nama_bps"] for r in json.loads(paths["provinces"].read_text())})
    result=master[[KEY,*IDENTITY]]
    for key,cols in [("x",X),("y",[*list(TOTALS)[1:],*QUALITY])]:
        frame=pd.read_csv(paths[key],dtype={KEY:str,"bps_provinsi":str})
        result=combine(result,frame[[KEY,*IDENTITY,*cols]])
    result=combine(result,coordinates(gpd.read_file(paths["big"],layer="kabkota")))
    reconcile(result)
    if len(result)!=514 or result.bps_provinsi.nunique()!=38:
        raise ValueError("Cakupan wilayah berbeda")
    outside=result.loc[~result.centroid_interior,[KEY,"nama_kabkota","part_count"]]
    report=dict(rows=len(result),columns=len(result.columns),provinces=38,totals=TOTALS,
                missing=int(result.isna().sum().sum()),multipart=int(result.multipart.sum()),
                multiple_components=int(result.part_count.gt(1).sum()),
                centroid_noninterior=outside.to_dict("records"),primary_noninterior=0,duplicate_primary_points=0)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=OUT.parent) as tmp:
        stage=Path(tmp)/"output"
        stage.mkdir()
        csv=stage/"master.csv"
        result.to_csv(csv,index=False)
        pd.testing.assert_frame_equal(result,pd.read_csv(csv,dtype={KEY:str,"bps_provinsi":str}),check_dtype=False)
        descriptions=["Kode kabupaten/kota BPS (teks 4 digit)","Kode provinsi BPS (teks 2 digit)","Nama kabupaten/kota","Nama provinsi",
                      "Penduduk Juni 2024 (jiwa)","Kemiskinan Maret 2024 (%)","RLS usia 25+ 2023 (tahun)",
                      *["Jumlah Protests menurut "+k for k in list(TOTALS)[1:]],
                      "Promosi karena ambiguitas","Promosi alias","Tambahan hanya permissive",
                      "Bujur titik interior utama (derajat)","Lintang titik interior utama (derajat)",
                      "Bujur centroid (derajat)","Lintang centroid (derajat)","Centroid dalam interior poligon sendiri","Geometri MultiPolygon","Jumlah komponen poligon"]
        pd.DataFrame({"kolom":result.columns,"definisi":descriptions}).to_csv(stage/"dictionary.csv",index=False)
        manifest=dict(inputs={k:dict(path=str(p.relative_to(ROOT)),sha256=hashes[k]) for k,p in paths.items()},
                      output_sha256=digest(csv),layer="kabkota",projection="EPSG:6933",output_crs="EPSG:4326",
                      primary="point_on_surface_largest_area_component")
        for name,obj in [("manifest",manifest),("validation",report)]:
            (stage/(name+".json")).write_text(json.dumps(obj,indent=2),encoding="utf8")
        if any(digest(p)!=hashes[k] for k,p in paths.items()):
            raise ValueError("Input berubah selama proses")
        if OUT.exists():
            if any(not (OUT/p.name).exists() or digest(p)!=digest(OUT/p.name) for p in stage.iterdir()):
                raise ValueError("Snapshot v1 berbeda")
        else:
            stage.rename(OUT)
    print(result.shape, len(outside), report["multipart"])


if __name__=="__main__":
    main()
