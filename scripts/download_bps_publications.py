"""Download the two approved publications through their current official catalogue links."""
import os
import re
import subprocess
from tempfile import TemporaryDirectory
from pathlib import Path

from src.protest_analysis.data.indicators import PDF, RAW, digest

EXPECTED = {
    "ipm": "bb50c8e7b9ca69f0acaeeaa52f0549cb9fc60e3133016b5573a85fcaea76d1a9",
    "poverty": "688773af5f99c83f76f791d6a200ba64f590cb6cb465b11a22e681388f79aa99",
}


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    for spec in PDF.values():
        tag, catalog_url = spec[0], spec[-1]
        dest = RAW/(tag+".pdf")
        if dest.exists() and digest(dest) == EXPECTED[tag] and (RAW/(tag+"_catalog.html")).exists():
            continue
        if dest.exists():
            raise ValueError(f"Periksa arsip {dest} sebelum mengunduh")
        with TemporaryDirectory(dir=RAW) as tmp:
            catalog = Path(tmp)/(tag+"_catalog.html")
            pdf = Path(tmp)/dest.name
            subprocess.run(["curl","--fail","-sSL","--max-time","90","-o",str(catalog),catalog_url],check=True)
            link = re.search(r'https://webapi\.bps\.go\.id/download\.php\?f=[\w=%.-]+',
                             catalog.read_text(encoding="utf8"))
            if not link:
                raise ValueError("Tautan unduh resmi tidak ditemukan")
            subprocess.run(["curl","--fail","-sSL","--max-time","120","-o",str(pdf),link[0]],check=True)
            if digest(pdf) != EXPECTED[tag]:
                raise ValueError(f"Edisi PDF {tag} berbeda; periksa sebelum standardisasi")
            os.replace(catalog, RAW/catalog.name)
            os.replace(pdf, dest)


if __name__ == "__main__":
    download()
